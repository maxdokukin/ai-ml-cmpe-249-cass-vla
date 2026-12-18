import sys, time, os, numpy as np
sys.path.insert(0, os.getcwd())
from metadrive.envs.metadrive_env import MetaDriveEnv
from metadrive.component.sensors.rgb_camera import RGBCamera
from metadrive.component.sensors.depth_camera import DepthCamera
def run(label, sensors, **kw):
    cfg = dict(map="SS", traffic_density=0.1, log_level=30, use_render=False, image_on_cuda=False, norm_pixel=False, stack_size=1, **kw)
    if sensors: cfg.update(image_observation=True, sensors=sensors, vehicle_config=dict(image_source=list(sensors)[0]))
    env = MetaDriveEnv(cfg); env.reset(seed=0)
    for _ in range(10): obs,*_ = env.step([0,.3])
    ts=[]
    for _ in range(30):
        t0=time.time(); obs,*_=env.step([0,.3]); ts.append(time.time()-t0)
    print(label, f"{np.mean(ts):.3f} s/step", flush=True)
    if sensors:
        img = np.asarray(obs["image"])[...,-1]
        print(" shape", img.shape, img.dtype, "range", img.min(), img.max())
        t0=time.time()
        for _ in range(1000): roi = np.ascontiguousarray(img[150:350, 250:550])
        print(f" ROI crop+copy: {(time.time()-t0)/1000*1e6:.0f} us")
        import PIL.Image as I
        t0=time.time()
        for _ in range(50): I.fromarray(img if img.shape[-1]==3 else img[...,0]).resize((224,224))
        print(f" resize to 224: {(time.time()-t0)/50*1e3:.2f} ms")
    env.close()
which = sys.argv[1]
if which=="none": run("no camera", None)
if which=="rgb": run("rgb 800x450", dict(rgb_camera=(RGBCamera,800,450)))
if which=="rgb_small": run("rgb 224x224", dict(rgb_camera=(RGBCamera,224,224)))
if which=="depth": run("depth 800x450", dict(depth_camera=(DepthCamera,800,450)))
