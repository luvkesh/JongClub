import sys, numpy as np, onnxruntime as ort, cv2
src,out=sys.argv[1],sys.argv[2]
im=cv2.imread(src)[:,:,::-1]; H,W=im.shape[:2]
s=ort.InferenceSession('/home/user/models/depth_anything_v2_small.onnx',providers=['CPUExecutionProvider'])
# multiple of 14, keep aspect, long side ~1036
L=1036; sc=L/max(H,W); h=int(round(H*sc/14))*14; w=int(round(W*sc/14))*14
x=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
x=(x-[0.485,0.456,0.406])/[0.229,0.224,0.225]
d=s.run(None,{s.get_inputs()[0].name:x.transpose(2,0,1)[None].astype(np.float32)})[0][0]
d=(d-d.min())/(d.max()-d.min())
d=cv2.resize(d,(W//2,H//2),interpolation=cv2.INTER_CUBIC)
cv2.imwrite(out,(np.clip(d,0,1)*255).astype(np.uint8)); print(out,d.shape)
