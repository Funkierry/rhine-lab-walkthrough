"""Blender 5.3 VSE • four-minute continuous camera, linked picture + three packed PCM strips.

Build: blender -b --factory-startup --python-exit-code 5 -P src/edit_film.py -- <MP4>
Append --check to audit an existing edit without saving a new project.
"""
from pathlib import Path
import argparse
import hashlib
import json
import math
import os
import sys
import wave
import bpy

W = Path(__file__).resolve().parents[1]
T = W.parent / '.cache' / 'Court' / 'Refit'
DST = W / 'Refit' / 'Edit.blend'
AUDIT = W / 'Refit' / 'check/edit_audit.json'
NX, NY, FPS, FRAMES = 3840, 2160, 120, 28800
RATE = 48000


def sha(path):
    with path.open('rb') as fp:
        return hashlib.file_digest(fp, 'sha256').hexdigest()


def relation(path):
    return bpy.path.relpath(str(path), start=str(DST.parent)) if path.drive.lower() == DST.drive.lower() else str(path)


def channels():
    mix = json.loads((W / 'audio/mix.json').read_text('utf8'))
    assert mix['rate'] == RATE and mix['frames'] == FRAMES and mix['samples'] == FRAMES * RATE // FPS
    assert mix['inputs']['Court/walk.json'] == sha(W / 'walk.json')
    source = {item['name']: item for item in mix['files']}
    tracks = [
        (1, '配乐', 'Music.wav', mix['track_gain']['music'] * mix['master_gain'], False, 'COLOR_04'),
        (2, '环境声 · 脚步、门机与电梯', 'Space.wav', mix['track_gain']['space'] * mix['master_gain'], False, 'COLOR_05'),
        (3, '原混音 · 对照', 'Final.wav', 1.0, True, 'COLOR_03'),
    ]
    result = {}
    for ch, label, name, volume, muted, color in tracks:
        item = source[name]
        path = (W / 'audio' / item['path']).resolve(strict=True)
        with wave.open(str(path), 'rb') as fp:
            assert (fp.getnchannels(), fp.getsampwidth(), fp.getframerate(), fp.getnframes()) == (2, 3, RATE, FRAMES * RATE // FPS)
        assert sha(path) == item['sha256'], name
        result[ch] = dict(path=path, label=label, volume=volume, mute=muted, color=color, sha256=item['sha256'])
    return result


def chapters():
    sections = json.loads((W / 'walk.json').read_text('utf8'))['sections']
    assert len(sections) == 18 and sections[0][1] == 1 and sections[-1][1] <= FRAMES
    assert all(a[1] < b[1] for a, b in zip(sections, sections[1:]))
    return [(frame, f'{n:02d}  {name}') for n, (name, frame) in enumerate(sections, 1)]


def build(movie, tracks, markers):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    scene = bpy.context.scene
    scene.name = '双庭环线  ·  参观剪辑'
    render = scene.render
    render.resolution_x, render.resolution_y, render.resolution_percentage = NX, NY, 100
    render.fps, render.fps_base = FPS, 1.
    scene.frame_start, scene.frame_end, scene.frame_step = 1, FRAMES, 1
    scene.view_settings.view_transform = 'Standard'
    scene.sync_mode = 'AUDIO_SYNC'
    scene.audio_volume = 1.
    render.use_sequencer = True
    render.use_compositing = False
    render.image_settings.media_type = 'VIDEO'
    render.image_settings.file_format = 'FFMPEG'
    enc = render.ffmpeg
    enc.format, enc.codec = 'MPEG4', 'H265'
    render.image_settings.color_depth = '10'
    enc.constant_rate_factor = 'HIGH'
    enc.audio_codec, enc.audio_mixrate, enc.audio_channels, enc.audio_bitrate = 'AAC', RATE, 'STEREO', 320
    enc.audio_volume = 1.
    render.filepath = relation(movie.parent / 'revisions' / 'Court_edit_')
    editor = scene.sequence_editor_create()
    editor.use_prefetch = False
    editor.use_cache_raw = False
    editor.use_cache_final = False
    picture = editor.strips.new_movie('双庭环线  ·  4K 120 fps', str(movie), 4, 1, fit_method='ORIGINAL')
    assert picture.duration == FRAMES and math.isclose(picture.fps, FPS, abs_tol=.001), (picture.duration, picture.fps)
    picture.filepath = relation(movie)
    picture.color_tag, picture.select = 'COLOR_06', False
    editor.channels[4].name = '画面 · 4K 120 fps'
    for ch, item in tracks.items():
        strip = editor.strips.new_sound(item['label'], str(item['path']), ch, 1)
        strip.sound.pack()
        strip.sound.filepath = relation(item['path'])
        strip.sound.use_memory_cache = False
        strip.show_waveform = True
        strip.color_tag, strip.select = item['color'], False
        strip.mute, strip.volume = item['mute'], item['volume']
        editor.channels[ch].name = item['label']
    for frame, name in markers:
        scene.timeline_markers.new(name, frame=frame)
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            area.type = 'SEQUENCE_EDITOR'
            sp = area.spaces.active
            sp.view_type = 'SEQUENCER_PREVIEW'
            sp.show_region_ui = False
    scene.frame_set(1)
    notes = bpy.data.texts.new('00 · 剪辑与听音')
    notes.write(
        '双庭环线　｜　04′00″　·　3840 × 2160　·　120 fps\n\n'
        '第 4 轨为外链画面，整条使用正式版影片。没有导入片内 AAC 音轨。\n'
        '第 1 轨为配乐，第 2 轨为空间声，默认同时播放。第 3 轨是完整混音，默认静音。'
        '如需对照，先将前两轨静音，再打开第 3 轨。三条 PCM 音轨均已打包。\n'
        '播放卡顿时，可手动降低预览分辨率。场景按原尺寸输出，再导出会重新编码。原片保持不变。\n'
        '动画与三维场景见同目录的 Promenade.blend。移动剪辑工程时，请保留影片的相对位置，或在第 4 轨重新选择影片。\n\n'
        + '画面文件　' + picture.filepath + '\n\n'
        + '\n'.join(f'{f:5d}　{label}' for f, label in markers)
    )
    operation = bpy.ops.wm.save_as_mainfile(filepath=str(DST), compress=True, relative_remap=False)
    if 'FINISHED' not in operation:
        raise RuntimeError('Blender could not save Edit.blend')


def verify(movie, tracks, markers):
    operation = bpy.ops.wm.open_mainfile(filepath=str(DST), load_ui=False, use_scripts=False)
    if 'FINISHED' not in operation:
        raise RuntimeError('Blender could not reopen Edit.blend')
    s = bpy.context.scene
    r = s.render
    assert (s.frame_start, s.frame_end, s.frame_step) == (1, FRAMES, 1)
    assert (r.resolution_x, r.resolution_y, r.resolution_percentage) == (NX, NY, 100)
    assert r.use_sequencer and r.fps == FPS and r.fps_base == 1.
    assert r.ffmpeg.audio_mixrate == RATE and r.ffmpeg.audio_channels == 'STEREO' and s.audio_volume == 1.
    assert r.ffmpeg.codec == 'H265' and r.image_settings.color_depth == '10'
    assert sorted((m.frame, m.name) for m in s.timeline_markers) == markers
    e = s.sequence_editor
    strips = sorted(e.strips, key=lambda q: q.channel)
    assert len(strips) == 4
    for ch, q in enumerate(strips, 1):
        assert q.channel == ch and q.duration == FRAMES and q.left_handle == 1 and q.right_handle == FRAMES+1
        assert not e.channels[ch].mute and not q.left_handle_offset and not q.right_handle_offset
    v = strips[-1]
    assert v.type == 'MOVIE' and not v.mute and math.isclose(v.fps, FPS, abs_tol=.001)
    assert Path(bpy.path.abspath(v.filepath)).resolve(strict=True) == movie
    assert (v.elements[0].orig_width, v.elements[0].orig_height) == (NX, NY)
    stems = []
    for q in strips[:-1]:
        item = tracks[q.channel]
        assert q.type == 'SOUND' and q.mute == item['mute'] and math.isclose(q.volume, item['volume'], abs_tol=1.e-6)
        assert q.sound.packed_file and not q.sound.use_mono and not q.sound_offset
        sound_sha = hashlib.sha256(q.sound.packed_file.data).hexdigest()
        assert sound_sha == item['sha256']
        stems.append(dict(channel=q.channel, label=q.name, volume=q.volume, mute=q.mute, sha256=sound_sha,
                          file=item['path'].name, packed_bytes=q.sound.packed_file.size))
    metrics = dict(blender=bpy.app.version_string, project=DST.name, sha256=sha(DST), frames=FRAMES, fps=FPS,
                   video=dict(file=v.filepath, channel=v.channel, width=NX, height=NY, bytes=movie.stat().st_size,
                              sha256=sha(movie), start=v.left_handle, end=v.right_handle-1),
                   packed_tracks=stems, channels=2, audio_sample_rate=RATE, audio_bits=24,
                   markers=markers, source_mix_sha256=sha(W/'audio/mix.json'), passed=True)
    AUDIT.parent.mkdir(exist_ok=True)
    AUDIT.write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding='utf8')
    print('Edit verified', DST, FRAMES, len(markers), 'markers, three packed audio strips', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('movie', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:])
    for k in ('TEMP', 'TMP', 'TMPDIR'):
        os.environ[k] = str(T)
    movie = args.movie.resolve(strict=True)
    tracks, markers = channels(), chapters()
    if not args.check:
        build(movie, tracks, markers)
    verify(movie, tracks, markers)
