"""Read-only Blender 5 QA. Run against Promenade.blend with -P src/audit_scene.py.
All frame numbers are one-based. Distances in metres, angles in degrees.
"""
from pathlib import Path
from collections import Counter, defaultdict
import hashlib
import json
import sys
import time
import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from plan import W, doors, mat3, FPS, N, RISE
from identity import _relief, SOURCE_SHA

# Allow linear F-curve resampling between keys while detecting visible offsets.
LIMITS = {'eye_m': .005, 'view_deg': .05, 'focus_m': .05, 'gate_m': .003,
          'lift_m': .003, 'seam_m': .006, 'world_m': .004}
issues = []


def check(condition, message):
    if not condition:
        issues.append(message)


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def vec(a):
    return np.round(np.asarray(a, dtype=float), 6).tolist()


def error(values, name, kind):
    v = np.abs(values)
    if v.ndim == 2:
        v = np.linalg.norm(v, axis=1)
    if not np.all(np.isfinite(v)):
        issues.append(name + ' has non-finite samples')
        return {'peak': None}
    j = int(np.argmax(v))
    check(v[j] <= LIMITS[kind], f'{name} at frame {j+1}: {v[j]:.7g} > {LIMITS[kind]}')
    return dict(peak=round(float(v[j]), 9), frame=j+1,
                rms=round(float(np.sqrt(np.mean(v*v))), 9),
                over_limit=int((v > LIMITS[kind]).sum()))


def read(owner, path, index, required=True):
    """Sample the action slot that is actually bound to this owner."""
    anim = owner.animation_data
    matches = []
    if anim and anim.action:
        for layer in anim.action.layers:
            for strip in layer.strips:
                if not hasattr(strip, 'channelbag'):
                    continue
                bag = strip.channelbag(anim.action_slot)
                if bag is not None:
                    matches.extend(f for f in bag.fcurves if f.data_path == path
                                   and f.array_index == index and not f.mute)
    label = f'{owner.name} {path}[{index}]'
    if not matches:
        check(not required, 'Missing F-curve: ' + label)
        value = owner.path_resolve(path)
        return np.full(N, float(value[index] if hasattr(value, '__len__') else value))
    check(len(matches) == 1, 'Multiple active channels: ' + label)
    fc = matches[0]
    check(fc.is_valid, 'Invalid F-curve: ' + label)
    return np.fromiter(map(fc.evaluate, range(1, N+1)), dtype=np.float64, count=N)


def angular(fwd, target):
    """Use the cross product for precision near a zero angle."""
    sine = np.linalg.norm(np.cross(fwd, target), axis=-1)
    cosine = np.sum(fwd*target, axis=-1)
    return np.degrees(np.arctan2(sine, cosine))


def camera_test(cam, eye, target, focus, sig):
    check(cam.parent is None and cam.rotation_mode == 'QUATERNION', 'Unexpected camera rig')
    check(cam.get('motion_sha256') == sig, 'Camera motion digest differs from motion.npz')
    position = np.column_stack([read(cam, 'location', i) for i in range(3)])
    q = np.column_stack([read(cam, 'rotation_quaternion', i) for i in range(4)])
    lengths = np.linalg.norm(q, axis=1)
    check(np.all(lengths > .9), 'Degenerate or near-zero camera quaternion')
    w, x, y, z = (q / np.maximum(lengths[:, None], 1e-12)).T
    # Camera optical axis is local -Z. Blender quaternions are stored as w,x,y,z.
    fwd = np.column_stack([-2*(x*z+w*y), 2*(w*x-y*z), 2*(x*x+y*y)-1])
    sharp = read(cam.data, 'dof.focus_distance', 0)
    return dict(name=cam.name, lens_mm=cam.data.lens, clip_start_m=cam.data.clip_start,
                eye_m=error(position-eye, 'Camera position', 'eye_m'),
                view_deg=error(angular(fwd, target), 'Camera axis', 'view_deg'),
                focus_m=error(sharp-focus, 'Focus distance', 'focus_m'))


def resources():
    checked = []
    packed = 0
    for plural in ('libraries', 'images', 'fonts', 'sounds', 'movieclips', 'cache_files',
                   'volumes', 'texts'):
        for data in getattr(bpy.data, plural, []):
            p = getattr(data, 'filepath', '')
            if getattr(data, 'is_in_memory', False) or not p or p == '<builtin>' or getattr(data, 'source', '') in ('VIEWER', 'GENERATED'):
                continue
            if getattr(data, 'packed_file', None) or getattr(data, 'packed_files', ()):
                packed += 1
                continue
            path = Path(bpy.path.abspath(p, library=data.library))
            if '<UDIM>' in str(path):
                paths = [Path(str(path).replace('<UDIM>', str(t.number))) for t in data.tiles]
            else:
                paths = [path]
            for src in paths:
                checked.append(dict(type=plural, name=data.name, file=str(src), exists=src.is_file()))
    missing = [r for r in checked if not r['exists']]
    absent = [f'{b.bl_rna.identifier} {b.name}' for b in bpy.data.user_map()
              if b is not None and getattr(b, 'is_missing', False)]
    check(not missing and not absent, 'Missing external resources or Blender data')
    return dict(packed=packed, checked_files=len(checked), missing=missing, missing_ids=absent,
                linked_libraries=len(bpy.data.libraries))


def identities(objects):
    """Verify source metadata and the actual relief geometry in local space."""
    marks = [ob for ob in objects if 'identity' in ob]
    counts = Counter()
    mesh_checks = {}
    fixed = []
    sig = SOURCE_SHA
    for ob in marks:
        h = int(ob.get('identity_half', -9))
        w = float(ob.get('identity_width_m', 0))
        counts[h] += 1
        label = ob.name
        check(ob.get('identity_sha256') == sig and ob.get('identity_source') == 'rhine.png',
              label + ': incorrect source')
        check(not ob.hide_render and ob.visible_camera, label + ': invisible to camera')
        if h not in (-1, 0, 1) or w <= 0 or ob.type != 'MESH':
            issues.append(label + ': invalid relief parameters')
            continue
        key = (ob.data.as_pointer(), w, h)
        if key not in mesh_checks:
            verts, faces, zones = _relief(w, h)
            mesh = ob.data
            match = len(mesh.vertices) == len(verts) and len(mesh.polygons) == len(faces)
            if match:
                local = np.empty((len(verts), 3), dtype='f4')
                mesh.vertices.foreach_get('co', local.ravel())
                match = bool(np.allclose(local, verts, atol=1.e-6, rtol=1.e-6))
            check(match and mesh.get('islands') == ' '.join(zones),
                  label + ': relief no longer matches the source geometry')
            mesh_checks[key] = match
        if h == 0:
            fixed.append(dict(name=label, width_m=w, xyz=vec(ob.matrix_world.translation)))
        else:
            check(1 <= int(ob.get('gate_index', 0)) <= len(doors), label + ': orphan half')
    check(counts[0] > 0, 'No complete reliefs found')
    check(counts[-1] == counts[1], 'Different numbers of left and right reliefs')
    return dict(relief_source_sha256=sig, objects=len(marks),
                full=counts[0], halves=counts[-1]+counts[1], left=counts[-1], right=counts[1],
                unique_relief_meshes=len(mesh_checks), matching_meshes=sum(mesh_checks.values()),
                complete_reliefs=fixed)


def origin(ob):
    return np.array(ob.matrix_world.translation, dtype=float)


def crossing_frames(eye, center, basis):
    relative = (eye-center) @ basis
    eligible = (np.abs(relative[:, 0]) < 1.) & (np.abs(relative[:, 1]) < .4)
    eligible &= np.abs(relative[:, 2]-1.622) < .45
    runs = np.flatnonzero(np.diff(np.r_[False, eligible, False])).reshape(-1, 2)
    return [int(a + np.argmin(np.abs(relative[a:b, 1]))) for a, b in runs]


def gate_tests(objects, eye, gates):
    components = defaultdict(list)
    crossings = set()
    carrier_tags = {}
    checks = {}
    for ob in objects:
        if 'gate_index' not in ob:
            check(not ob.get('slide'), ob.name + ': slider without gate index')
            continue
        i = int(ob['gate_index'])
        travel = float(ob.get('travel_m', 0.))
        if not (1 <= i <= len(doors) and travel and ob.parent and ob.parent.type == 'EMPTY'):
            issues.append(ob.name + ': invalid carrier or gate tag')
            continue
        components[i].append(ob)
        tag = carrier_tags.setdefault(ob.parent, (i, travel))
        check(tag == (i, travel), ob.name + ': inconsistent carrier parameters')
    for key, (x, y, z, yaw, style) in doors.items():
        i = int(key)
        basis = mat3(yaw)
        center = np.array([x, y, z])
        hits = crossing_frames(eye, center, basis)
        crossings.update(hits)
        check(bool(hits) or key == '22', 'No crossing at D' + key)
        profiles = []
        for carrier, (id_, stroke) in carrier_tags.items():
            if id_ != i:
                continue
            planned = gates[:, i-1]*stroke
            actual = read(carrier, 'location', 0, required=bool(np.ptp(planned)))
            profiles.append(dict(carrier=carrier.name, stroke_m=stroke, children=sum(
                ob.parent == carrier for ob in components[i]),
                error_m=error(actual-planned, carrier.name, 'gate_m')))
        check(len(profiles) >= 2, 'D' + key + ': missing animated leaves')
        signs = [ob for ob in components[i] if 'identity' in ob]
        pairs = []
        offsets = []
        base = center.copy()
        if key == '21':
            base[2] -= RISE
        for ob in signs:
            # The rear lettering reverses its local X relative to the portal.
            rotation = basis.T @ np.array(ob.matrix_world.to_quaternion().to_matrix())
            side = -1 if rotation[0, 0] > 0 else 1
            check(-side*rotation[0, 0] > .9999 and rotation[2, 2] > .9999,
                  ob.name + ': relief rotated away from door')
            half = int(ob['identity_half'])
            pairs.append((side, half))
            travel = float(ob['travel_m'])
            check(abs(travel + side*half*1.14) < .0001, ob.name + ': half bound to wrong leaf')
            ref=base.copy()
            if ob.get('landing'):
                ref=center.copy();ref[1]+=.52 if i==20 else -.52
                check(side==(-1 if i==20 else 1),'Reversed landing mark')
            local = (origin(ob)-ref) @ basis
            local[0] -= travel*gates[0, i-1]
            yy = -.032+side*.020 if style == 4 else -.046+side*.043
            offsets.append(float(np.linalg.norm(local-[0., yy, 1.49])))
        both = sorted(pairs) == [(-1,-1), (-1,1), (1,-1), (1,1)]
        check(both, 'D' + key + ': missing or duplicated half on a door face')
        check(max(offsets, default=0.) < LIMITS['seam_m'], 'D' + key + ': misplaced joint')
        checks[key] = dict(sliders=len(components[i]), channels=profiles,
                           crossings=[j+1 for j in hits], double_sided=both,
                           halves=len(signs), seam_error_m=max(offsets, default=None))
    return components, checks, crossings


def worlds(scene, cam, cab, components, frames, eye, target, gates, dz, car):
    """Frame-set probes verify parenting, constraints and world-space translations."""
    out = []
    moving = [(ob, int(ob.get('gate_index', 0)), float(ob.get('travel_m', 0)), origin(ob))
              for ob in set(car).union(*components.values())]
    xaxes = {int(k): mat3(d[3])[:, 0] for k, d in doors.items()}
    portals = {k: scene.objects.get('Portal ' + k) for k in doors}
    for k, portal in portals.items():
        check(portal is not None, 'Missing portal root D' + k)
    for j in sorted(frames):
        scene.frame_set(int(j)+1)
        eye_gap = float(np.linalg.norm(origin(cam)-eye[j]))
        axis = -np.asarray(cam.matrix_world.to_3x3())[:, 2]
        view_gap = float(angular(axis, target[j]))
        lift_gap = float(abs(origin(cab)[2]-dz[j]))
        worst = {'error_m': 0., 'object': None}
        sign_peak = 0.
        heights = {}
        for k, portal in portals.items():
            if portal is None:
                continue
            expected = np.array(doors[k][:3], dtype=float)
            if k in ('20', '21'):
                expected[2] += dz[j] - (RISE if k == '21' else 0.)
                heights[k] = float(origin(portal)[2])
            gap = float(np.linalg.norm(origin(portal)-expected))
            if gap > worst['error_m']:
                worst = dict(error_m=gap, object=portal.name)
        for ob, i, stroke, start in moving:
            expected = start.copy()
            if i:
                expected += xaxes[i]*stroke*(gates[j, i-1]-gates[0, i-1])
            if ob.get('cab'):
                expected[2] += dz[j]-dz[0]
            gap = float(np.linalg.norm(origin(ob)-expected))
            if 'identity' in ob:
                sign_peak = max(sign_peak, gap)
            if gap > worst['error_m']:
                worst = dict(error_m=gap, object=ob.name)
        check(eye_gap <= LIMITS['eye_m'] and view_gap <= LIMITS['view_deg'],
              f'Camera world transform at {j+1}')
        check(lift_gap <= LIMITS['lift_m'] and worst['error_m'] <= LIMITS['world_m'],
              f'World displacement at {j+1}, {worst}')
        out.append(dict(frame=int(j)+1, eye_m=eye_gap, view_deg=view_gap, lift_m=lift_gap,
                        cab_z=float(origin(cab)[2]), threshold_z=heights,
                        sign_error_m=sign_peak, worst=worst))
    return out


def main():
    start = time.monotonic()
    s = bpy.context.scene
    cam = s.camera
    cab = s.objects['Elevator travel']
    s.frame_set(1)
    scene_objects = list(s.objects)
    source = W/'refs'/'rhine.png'
    sig = digest(source) if source.is_file() else None
    # Masters made before brand_mode was introduced always packed the reference.
    mode = s.get('brand_mode', 'packed')
    check(mode in ('packed', 'vector-only'), 'Invalid brand mode')
    if sig is not None:
        check(sig == SOURCE_SHA, 'Supplied image digest differs from the relief source')
    packed = [hashlib.sha256(im.packed_file.data).hexdigest()
              for im in bpy.data.images if im.packed_file and
              bpy.path.basename(im.filepath).lower() == 'rhine.png']
    if mode == 'packed':
        check(sig is not None and s.get('brand_reference') == sig, 'Missing or changed brand reference')
        check(packed == [SOURCE_SHA], 'Packed rhine.png differs from reference or is absent')
    else:
        check(not packed and not s.get('brand_reference'), 'Unexpected reference in vector-only scene')
        print('Reference PNG not packed. Checking modeled relief geometry and metadata.', flush=True)
    motion = W/'motion.npz'
    motion_sha = digest(motion)
    with np.load(motion, allow_pickle=False) as data:
        eye, aim, focus, gates, dz = [data[key].astype(float)
                                   for key in ('eye', 'aim', 'focus', 'gate', 'dz')]
    assert eye.shape == aim.shape == (N, 3) and gates.shape == (N, len(doors))
    dz = dz.reshape(N)
    focus = focus.reshape(N)
    check(s.frame_start == 1 and s.frame_end == N and s.render.fps/s.render.fps_base == FPS,
          'Scene timeline differs from plan')
    check(cab.parent is None, 'Lift master is not in world coordinates')
    car = [ob for ob in scene_objects if ob.get('cab')]
    check(len(car) > 0, 'No carriage parts tagged')
    target = aim-eye
    camera = camera_test(cam, eye, target, focus, motion_sha)
    lift = error(read(cab, 'location', 2)-dz, 'Cabin', 'lift_m')
    print('Camera and lift', camera, lift, flush=True)
    brand = identities(scene_objects)
    brand.update(mode=mode, reference='refs/rhine.png' if sig is not None else None,
                 sha256=sig, packed=bool(packed))
    brand['packed_sha256'] = packed
    refs = resources()
    components, summary, frames = gate_tests(scene_objects, eye, gates)
    brand['double_sided_gates'] = sum(v['double_sided'] for v in summary.values())
    gate_peak = max((c['error_m']['peak'] or 0. for r in summary.values()
                     for c in r['channels']), default=0.)
    print('Doors', len(summary), 'max error', gate_peak, 'signs', brand['objects'],
          'external files missing', len(refs['missing']), flush=True)
    frames.update((0, N-1, int(np.argmin(abs(dz-.5*RISE)))))
    samples = worlds(s, cam, cab, components, frames, eye, target, gates, dz, car)
    check(motion_sha == digest(motion), 'motion.npz changed during the check')
    result = dict(passed=not issues, blend=Path(bpy.data.filepath).name,
                  frames=N, fps=FPS, motion_sha256=motion_sha, tolerances=LIMITS,
                  scene_objects=len(scene_objects), by_type=Counter(o.type for o in scene_objects),
                  resources=refs, identity=brand, camera=camera, lift_m=lift, cab_parts=len(car),
                  gate_peak_m=gate_peak, gates=summary, world_samples=samples,
                  issues=issues, seconds=round(time.monotonic()-start, 2),
                  method='All integer frames evaluated via the bound Blender 5 action slot. '
                         'World transforms sampled at each crossing, lift midpoint and endpoints. '
                         'Sign checks compare local relief vertices, face counts and island metadata. '
                         'Asset paths checked for external files; packed reference hashed when present.')
    (W/'assembly.json').write_text(json.dumps(result, ensure_ascii=False, indent=2,
                                               allow_nan=False), encoding='utf8')
    for item in issues[:25]:
        print('REVIEW', item, flush=True)
    print('ASSEMBLY', result['passed'], len(issues), 'issues,',
          len(samples), 'world samples,', result['seconds'], 's', flush=True)


if __name__ == '__main__':
    main()
