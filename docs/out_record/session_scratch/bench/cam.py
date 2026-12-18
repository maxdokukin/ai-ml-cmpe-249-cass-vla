import sys, time, os, traceback
sys.path.insert(0, os.getcwd())
mode = sys.argv[1]; out = sys.argv[2]
from metadrive.envs.metadrive_env import MetaDriveEnv
from metadrive.component.sensors.rgb_camera import RGBCamera
W, H = 800, 450
if mode == "tiny":
    from panda3d.core import loadPrcFileData
    loadPrcFileData("", "load-display p3tinydisplay\nwindow-type offscreen")
cfg = dict(map="SS", traffic_density=0.1, num_scenarios=1, start_seed=0, log_level=30, use_render=False,
           image_observation=True, image_on_cuda=False, norm_pixel=False,
           sensors=dict(rgb_camera=(RGBCamera, W, H)), vehicle_config=dict(image_source="rgb_camera"),
           stack_size=1)
if mode == "tiny": cfg["window_size"] = (W, H)
env = MetaDriveEnv(cfg)
try:
    env.reset(seed=0)
    for _ in range(20): obs, *_ = env.step([0, 0.5])
    ts = []
    for _ in range(20):
        t0 = time.time(); obs, *_ = env.step([0, 0.5]); ts.append(time.time() - t0)
    import numpy as np
    img = obs["image"] if isinstance(obs, dict) else obs
    img = np.asarray(img)[..., -1] if img.ndim == 4 else np.asarray(img)
    print("obs shape", img.shape, img.dtype, "min/max/mean", img.min(), img.max(), img.mean())
    print(f"sec/step with camera: {sum(ts)/len(ts):.3f}")
    ts2 = []
    cam = env.engine.get_sensor("rgb_camera")
    for _ in range(10):
        t0 = time.time(); a = cam.perceive(to_float=False); ts2.append(time.time() - t0)
    print(f"sec/perceive: {sum(ts2)/len(ts2):.3f}", getattr(a, "shape", None))
    from PIL import Image
    arr = np.asarray(img)
    if arr.dtype != np.uint8: arr = (arr * 255).clip(0, 255).astype("uint8")
    Image.fromarray(arr[..., ::-1] if False else arr).save(out)
    print("bytes/frame raw", arr.nbytes, "png", os.path.getsize(out))
finally:
    env.close()
