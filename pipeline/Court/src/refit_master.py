"""Refit edition of the 240-second single-camera film.

python -B src/refit_master.py pack
python -B src/refit_master.py view
python -B src/refit_master.py verify

Only the 2-second logo overlay is encoded again in the 4K master.
Encode Court/audio/Final.wav once. Pass pack --reuse-aac for the previous mix.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import statistics
import subprocess as sp
import uuid

COURT = Path(__file__).resolve().parents[1]
BASE = COURT / 'Refit'
CHECK = BASE / 'check'
OUT = COURT.parent / 'output' / 'Court'
PREVIOUS = OUT / 'Logo/Rhine_Court_Logo_4K120.mp4'
UHD = OUT / 'Refit/Rhine_Court_4K120.mp4'
HD = OUT / 'Refit/Rhine_Court_1080p60.mp4'
TITLE = COURT / 'opener/Rhine_Open.ass'
FF = [os.environ.get('RHINE_FFMPEG', 'ffmpeg'), '-v', 'error', '-nostdin', '-n', '-xerror']
FP = [os.environ.get('RHINE_FFPROBE', 'ffprobe'), '-v', 'error', '-of', 'json']
COLOR = '-color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709'.split()
MUX = '-movflags +write_colr+faststart -video_track_timescale 120000 -movie_timescale 120000'.split()
BT = '=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0'
GPU = '-hwaccel cuda -hwaccel_output_format cuda'.split()
SCALE = r'select=not(mod(n\,2)),settb=1/60,setpts=N,scale_cuda=1920:1080:format=nv12:interp_algo=lanczos'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def dump(path, record):
    temp = path.with_suffix('.' + uuid.uuid4().hex + '.tmp')
    temp.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding='utf8')
    temp.replace(path)


def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def probe(path):
    return json.loads(sp.check_output([*FP, '-show_streams', '-show_chapters', '-show_format',
                                      '-show_data_hash', 'sha256', path]))


def timeline(path):
    rows = json.loads(sp.check_output([*FP, '-show_entries',
        'packet=stream_index,pts,dts,duration,size,pos,flags', path]))['packets']
    return [[(int(p['pts']), int(p['dts']), int(p['duration']), p['flags'], int(p['size']), int(p['pos']))
             for p in rows if p['stream_index'] == kind] for kind in (0, 1)]


def audio_hash(path):
    data = sp.check_output([*FF, '-i', path, '-map', '0:a:0', '-c:a', 'copy', '-f', 'hash', '-'])
    return data.decode('ascii').strip().split('=')[1]


def video(meta, fps, duration):
    v = meta['streams'][0]
    params = ((3840, 2160, 'hevc', 'hvc1', 'Main 10', 'yuv420p10le') if fps == 120
              else (1920, 1080, 'h264', 'avc1', 'High', 'yuv420p'))
    keys = ('width', 'height', 'codec_name', 'codec_tag_string', 'profile', 'pix_fmt')
    require(tuple(v[k] for k in keys) == params, 'Invalid video format: ' + meta['format']['filename'])
    require(v['r_frame_rate'] == v['avg_frame_rate'] == f'{fps}/1'
            and v['time_base'] == '1/120000' and int(v['start_pts']) == 0
            and int(v['duration_ts']) == duration * 120000 and int(v['nb_frames']) == fps * duration,
            'Invalid duration or frame count: ' + meta['format']['filename'])
    require(v['color_primaries'] == v['color_space'] == v['color_transfer'] == 'bt709'
            and v['color_range'] == 'tv', 'Bad color tags')
    return v


def make_soundtrack():
    """Create a chaptered AAC reference without a previous movie."""
    pcm = COURT / 'audio' / 'Final.wav'
    if not pcm.is_file():
        raise FileNotFoundError('Supply Court/audio/Final.wav or run sound_court.py --ambient')
    track = probe(pcm)['streams'][0]
    require(track['codec_name'].startswith('pcm_') and int(track['sample_rate']) == 48000
            and track['channels'] == 2 and int(track['duration_ts']) == 11520000,
            'Final.wav must contain exactly 240 seconds of stereo PCM at 48 kHz')
    sections = load(BASE / 'walk.json')['sections']
    times = [round((frame-1)*1000/120) for _, frame in sections] + [240000]
    require(len(sections) == 18 and times[0] == 0 and all(b>a for a,b in zip(times,times[1:])),
            'Check chapter positions in walk.json')
    rows = [';FFMETADATA1', 'title=双庭环线 · 长廊精修']
    for (title, _), start, end in zip(sections, times, times[1:]):
        title = ''.join(('\\' + c) if c in '\\=;#\n' else c for c in title)
        rows.extend(['[CHAPTER]', 'TIMEBASE=1/1000', f'START={start}', f'END={end}', f'title={title}'])
    audio = CHECK / ('Soundtrack_' + uuid.uuid4().hex[:8] + '.mp4')
    meta = audio.with_suffix('.ffmeta')
    meta.write_text('\n'.join(rows) + '\n', encoding='utf8')
    sp.run([*FF, '-i', pcm, '-f', 'ffmetadata', '-i', meta, '-map', '0:a:0',
            '-map_metadata', '1', '-map_chapters', '1', '-c:a', 'aac', '-b:a', '320k',
            '-ar', '48000', '-movie_timescale', '120000', audio], check=True)
    return audio


def reference(path, first):
    meta = probe(path)
    index, stream = next((i, s) for i, s in enumerate(meta['streams']) if s['codec_type'] == 'audio')
    require(stream['codec_name'] == 'aac' and stream['channels'] == 2
            and int(stream['sample_rate']) == 48000 and int(stream['duration_ts']) == 11520000
            and len(meta['chapters']) == 18, 'Expected a 240-second AAC mix and 18 chapters')
    meta['audio_index'] = index
    meta['hevc_header'] = video(probe(first), 120, 20)['extradata_hash']
    return meta


def check_program(path, fps, ref):
    meta = probe(path)
    v = video(meta, fps, 240)
    if fps == 120:
        require(v['extradata_hash'] == ref['hevc_header'], 'HEVC headers differ')
    require(meta['chapters'] == ref['chapters'] and len(meta['chapters']) == 18, 'Chapter mismatch')
    require(float(meta['format']['duration']) == 240. and
            meta['format']['tags']['title'] == ref['format']['tags']['title'], 'Title/duration mismatch')
    a = meta['streams'][1]
    require(a['codec_name'] == 'aac' and a['channels'] == 2 and a['time_base'] == '1/48000'
            and int(a['duration_ts']) == 11520000 and int(a['start_pts']) == 0
            and a['extradata_hash'] == ref['streams'][ref['audio_index']]['extradata_hash'], 'AAC format mismatch')
    return v


def logo(first, target):
    # Use the vector overlay from intro_logo.py, applied to the NEW first GOP.
    args = ('-c:v hevc_nvenc -preset p5 -tune hq -profile:v main10 -tier high -rc vbr '
            '-cq 14 -b:v 0 -maxrate 136M -bufsize 224M -g 240 -bf 3 -spatial-aq 1 '
            '-aq-strength 6 -tag:v hvc1').split()
    sp.run([*FF, '-threads', '5', '-t', '2', '-i', first, '-map', '0:v:0',
            '-map_metadata', '-1', '-map_chapters', '-1', '-vf', f'ass={TITLE.name},format=p010le',
            '-r', '120', '-fps_mode', 'cfr', '-frames:v', '240', *args,
            *COLOR, '-bsf:v', 'hevc_metadata' + BT, *MUX, target], cwd=TITLE.parent, check=True)


def prep(parts, head, listing, ref):
    # Start each concatenated stream at an actual IDR. Disallow incompatible HEVC headers.
    header = ref['hevc_header']
    for path in parts:
        require(video(probe(path), 120, 20)['extradata_hash'] == header, f'Header mismatch {path}')
    keys = timeline(parts[0])[0]
    require(keys[240][0:2] == (240000, 237000) and keys[240][3].startswith('K'), 'No 2 s IDR')
    logo(parts[0], head)
    require(video(probe(head), 120, 2)['extradata_hash'] == header, 'Logo headers differ')
    def entry(path):
        # Escape apostrophes in the checkout path using FFconcat quoting rules.
        return "file '" + path.as_posix().replace("'", "'\\''") + "'"
    rows = ['ffconcat version 1.0', entry(head), 'duration 2.000000',
            entry(parts[0]), 'inpoint 2.000000', 'duration 18.000000']
    for path in parts[1:]:
        rows.extend([entry(path), 'duration 20.000000'])
    listing.write_text('\n'.join(rows) + '\n', encoding='utf8')


def mux(listing, dest, soundtrack, limit=()):
    sp.run([*FF, '-f', 'concat', '-safe', '0', '-auto_convert', '0', '-i', listing,
            '-i', soundtrack, '-map', '0:v:0', '-map', '1:a:0', '-map_chapters', '1',
            '-map_metadata', '1', '-c', 'copy', '-tag:v', 'hvc1', *COLOR, *MUX, *limit, dest], check=True)


def downscale(src, dest):
    enc = ('-r 60 -fps_mode cfr -c:v h264_nvenc -preset p5 -profile:v high '
           '-rc vbr -cq 17 -b:v 0 -g 120 -bf 3').split()
    sp.run([*FF, *GPU, '-i', src, '-map', '0:v:0', '-map', '0:a:0', '-map_chapters', '0',
            '-map_metadata', '0', '-vf', SCALE, *enc, *COLOR, '-bsf:v', 'h264_metadata' + BT,
            '-c:a', 'copy', *MUX, dest], check=True)


def fresh(dest, budget):
    dest.parent.mkdir(exist_ok=True, parents=True)
    if dest.exists():
        raise FileExistsError(dest)
    if shutil.disk_usage(dest.parent).free < budget:
        raise OSError(f'Not enough space in {dest.parent} for {budget} bytes')
    return dest.parent / ('.' + dest.stem + '-' + uuid.uuid4().hex[:10] + '.mp4')


def pack(reuse_aac=False):
    parts = [BASE / 'parts' / f'Court_{k:02d}.mp4' for k in range(1, 13)]
    tmp = fresh(UHD, sum(p.stat().st_size for p in parts) + 300_000_000)
    from intro_logo import design
    design()
    soundtrack = PREVIOUS if reuse_aac else make_soundtrack()
    ref = reference(soundtrack, parts[0])
    head = CHECK / ('Opening_' + uuid.uuid4().hex[:8] + '.mp4')
    listing = head.with_suffix('.ffconcat')
    records = []
    sources = set()
    for k, p in enumerate(parts):
        row = dict(path=str(p), size=p.stat().st_size, sha256=sha(p))
        if p.with_suffix('.json').is_file():
            info = load(p.with_suffix('.json'))
            if info.get('source'):
                sources.add(info['source'])
            require(info.get('sha256', row['sha256']) == row['sha256'] and
                    info.get('first', k*2400+1) == k*2400+1 and
                    info.get('last', (k+1)*2400) == (k+1)*2400, f'Input record mismatch {p}')
        records.append(row)
    require(len(sources) <= 1, 'The segments belong to different scene or shader revisions')
    print('Validated input files, building the 240-frame logo', flush=True)
    prep(parts, head, listing, ref)
    print('Joining 12 segments with original AAC and chapters', flush=True)
    mux(listing, tmp, soundtrack)
    v = check_program(tmp, 120, ref)
    sig = sha(tmp)
    tmp.rename(UHD)
    dump(CHECK / 'feature.json', dict(main=str(UHD), size=UHD.stat().st_size, sha256=sig,
         parts=records, intro=str(head), overlay=str(TITLE), overlay_sha256=sha(TITLE),
         reference=str(soundtrack), reuse_aac=reuse_aac, audio_sha256=audio_hash(soundtrack), shot_frames=28800, video_4k=v, chapters=ref['chapters']))
    print('PACKED', UHD, UHD.stat().st_size, sig, flush=True)


def view():
    tmp = fresh(HD, 1_500_000_000)
    print('Encoding H.264 1080p60', flush=True)
    downscale(UHD, tmp)
    records = load(CHECK / 'feature.json')
    ref = reference(Path(records['reference']), Path(records['parts'][0]['path']))
    v = check_program(tmp, 60, ref)
    sig = sha(tmp)
    tmp.rename(HD)
    dump(CHECK / 'playback.json', dict(file=str(HD), bytes=HD.stat().st_size, sha256=sig, stream=v))
    print('PLAYBACK', HD, HD.stat().st_size, sig, flush=True)



def inspect_time(meta, fps, secs, audio=None):
    v, a = meta
    step = 120000 // fps
    require(len(v) == fps * secs and sorted(row[0] for row in v) == list(range(0, secs*120000, step)),
            f'{fps} fps presentation discontinuity')
    require(all(row[2] == step for row in v) and
            all(y[1]-x[1] == step for x, y in zip(v, v[1:])), f'{fps} fps decode discontinuity')
    if audio is not None:
        require([p[:5] for p in a] == [p[:5] for p in audio], 'AAC packet durations / timestamps changed')
        require(all(x[0]+x[2] == y[0] for x, y in zip(a, a[1:])) and
                a[0][0] <= 0 and a[-1][0] + a[-1][2] == secs * 48000, 'AAC presentation timeline')
    return dict(frames=len(v), fps=fps, seconds=secs, first_pts=v[0][0], last_pts=max(x[0] for x in v),
                constant_duration_ticks=step, monotonic_dts=True, audio_packets=len(a))


def check_splices(movie, packets, opening, parts):
    # Compare every size, PTS, DTS and flag to the expected source packet in decode order.
    # Inspect bytes of the complete overlay and both ends of each copied range.
    entries = [(opening, 0)] + [(p, 240 if i == 0 else 0) for i, p in enumerate(parts)]
    total, verified, result = 0, 0, []
    with movie.open('rb') as target:
        for src, offset in entries:
            segment = timeline(src)[0][offset:]
            shift = (total-offset)*1000
            require(segment[0][3].startswith('K') and segment[0][0] == offset*1000,
                    f'Non-IDR splice into {src}')
            for index, row in enumerate(segment):
                expected = (row[0]+shift, row[1]+shift, *row[2:5])
                require(packets[total+index][:5] == expected, f'Packet mismatch at {total+index} / {src}')
            chosen = (list(range(len(segment))) if total == 0 else
                      [*range(12), *range(len(segment)-12, len(segment))])
            with src.open('rb') as source:
                for k in chosen:
                    source.seek(segment[k][5])
                    target.seek(packets[total+k][5])
                    n = segment[k][4]
                    raw = source.read(n)
                    require(len(raw) == n and raw == target.read(n), f'Compressed data mismatch {src} / {k}')
            result.append(dict(first_frame=total+1, start_s=total/120, packets=len(segment),
                               source=str(src), verified_bytes_of_packets=len(chosen)))
            total += len(segment)
            verified += len(chosen)
    require(total == len(packets), 'Unexpected tail')
    return dict(matched_headers=total, matched_payloads=verified, ranges=result)


def decode_view(movie, seconds):
    # Decode the entire HD program at maximum speed, including audio.
    # Keep only a small window of luma frames around each join.
    import numpy as np
    width, height = 192, 108
    length = width * height
    framesize = length * 3 // 2
    joins = [2, *range(20, seconds, 20)]
    wanted = {second * 60 + offset for second in joins for offset in range(-10, 10)}
    vf = f'scale_cuda={width}:{height}:format=nv12:interp_algo=bilinear,hwdownload,format=nv12'
    args = [*FF, *GPU, '-i', movie, '-map', '0:v:0', '-vf', vf, '-fps_mode', 'passthrough',
            '-f', 'rawvideo', '-pix_fmt', 'nv12', 'pipe:1', '-map', '0:a:0', '-f', 'null', '-']
    count = 0
    shots = {}
    with sp.Popen(args, stdout=sp.PIPE, bufsize=framesize*10) as process:
        while True:
            data = process.stdout.read(framesize)
            if not data:
                break
            require(len(data) == framesize, 'Partial decoded frame')
            if count in wanted:
                shots[count] = np.frombuffer(data[:length], dtype=np.uint8).astype(np.float32)
            count += 1
        require(process.wait() == 0, 'HD decode failed')
    require(count == seconds*60 and wanted == shots.keys(), 'Missing HD sample')
    samples = []
    for t in joins:
        i = t*60
        delta = [float(abs(shots[j]-shots[j-1]).mean()) for j in range(i-9, i+10)]
        step, local = delta[9], statistics.median(delta)
        samples.append(dict(second=t, before_frame=i, after_frame=i+1, mean_abs_y_change=round(step,5),
                            local_median=round(local,5), ratio=round(step/max(.01,local),3),
                            review=bool(step > 25 or (step > 5 and step > 3.5 * local))))
    return dict(decoded_frames=count, decoded_audio=True, joins=samples,
                review=[x['second'] for x in samples if x['review']])


def verify():
    records = load(CHECK / 'feature.json')
    soundtrack = Path(records['reference'])
    ref = reference(soundtrack, Path(records['parts'][0]['path']))
    reference_hash = audio_hash(soundtrack)
    require(reference_hash == records['audio_sha256'], 'Reference audio changed after packing')
    ref_audio = timeline(soundtrack)[ref['audio_index']]
    reports = {}
    for target, fps in ((UHD, 120), (HD, 60)):
        print('Checking', target.name, flush=True)
        check_program(target, fps, ref)
        v, a = timeline(target)
        report = inspect_time((v, a), fps, 240, ref_audio)
        require(audio_hash(target) == reference_hash, f'AAC data changed: {target}')
        report.update(file=str(target), audio_sha256=reference_hash, identical_audio=True, chapters=18)
        if fps == 120:
            report['copy'] = check_splices(target, v, Path(records['intro']),
                                             [Path(row['path']) for row in records['parts']])
        else:
            report['decode'] = decode_view(target, 240)
        reports[target.stem] = report
    review = reports[HD.stem]['decode']['review']
    dump(CHECK / 'master_audit.json', dict(passed=True, review=review, reference=str(soundtrack), files=reports))
    print('QC PASS. 28800 + 14400 frames, 18 chapters, AAC identical, join review:', review, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Build and validate the restored Court releases.')
    parser.add_argument('step', choices=['pack', 'view', 'verify'])
    parser.add_argument('--reuse-aac', action='store_true', help='Reuse AAC and chapters of the local logo master')
    args = parser.parse_args()
    if args.reuse_aac and args.step != 'pack':
        parser.error('--reuse-aac is only for pack')
    CHECK.mkdir(exist_ok=True, parents=True)
    cache = COURT.parent / '.cache' / 'Court' / 'Refit'
    cache.mkdir(parents=True, exist_ok=True)
    os.environ['TEMP'] = os.environ['TMP'] = str(cache)
    {'pack': lambda: pack(args.reuse_aac), 'view': view, 'verify': verify}[args.step]()
