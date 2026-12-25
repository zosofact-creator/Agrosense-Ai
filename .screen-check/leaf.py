import sys, cv2, numpy as np
img = np.full((900, 900, 3), (205, 210, 208), np.uint8)
cv2.ellipse(img, (450, 450), (400, 200), 20, 0, 360, (45, 140, 60), -1)
cv2.line(img, (90, 320), (810, 580), (80, 180, 110), 8)
for x, y in ((330, 380), (440, 500), (560, 470), (390, 520), (620, 560), (500, 400)):
    cv2.circle(img, (x, y), 26, (30, 70, 120), -1)
img = (img + np.random.default_rng(1).integers(0, 18, img.shape)).clip(0, 255).astype("uint8")
cv2.imwrite(sys.argv[1], img)
