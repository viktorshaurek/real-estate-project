# puts the pictures of test_page.py on three sheets: S1, S2 desktop, S3 phone. run in the same folder
import cv2,numpy as np
L=[cv2.imread(f'sc_d{i}.jpg') for i in range(1,14)]; L=[cv2.resize(x,(960,540)) for x in L if x is not None]
while len(L)%2 or len(L)<10: L.append(L[0]*0)
cv2.imwrite('S1.jpg',np.vstack([np.hstack(L[i:i+2]) for i in range(0,8,2)])); cv2.imwrite('S2.jpg',np.vstack([np.hstack(L[i:i+2]) for i in range(8,len(L),2)]))
M=[cv2.imread(f'sc_m{i}.jpg') for i in range(1,14)]; M=[m for m in M if m is not None]
if M:
    while len(M)<14: M.append(M[0]*0)
    cv2.imwrite('S3.jpg',np.vstack([np.hstack(M[:7]),np.hstack(M[7:14])]))
