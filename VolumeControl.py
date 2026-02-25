import cv2
import time
import numpy as np
import HandTrackingModule as htm
import math
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume


# wCam, hCam = 640, 480
wCam, hCam = 640, 480


detector = htm.handDetector(detectionCon=0.7, maxHands=1)
cap = cv2.VideoCapture(0)
cap.set(3,wCam)
cap.set(4,hCam)

pTime = 0
cTime = 0

# sound
devices = AudioUtilities.GetSpeakers()
interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
volume = cast(interface, POINTER(IAudioEndpointVolume))

volRange = volume.GetVolumeRange()
print(volume.GetVolumeRange())

minVol = volRange[0]
maxVol = volRange[1]
vol = 0
vol_percent = 0

while True:
    success, img = cap.read()
    img = detector.findHands(img)
    LmList = detector.findPosition(img, draw= False)
    if len(LmList) != 0:
        # print(LmList[4], LmList[8])

        x1, y1 = LmList[4][1], LmList[4][2]
        x2, y2 = LmList[8][1], LmList[8][2]
        cx, cy = (x1+x2) // 2, (y1+y2)//2

        cv2.circle(img, (x1,y1), 10, (255,255,255), cv2.FILLED)
        cv2.circle(img, (x2,y2), 10, (255,255,255), cv2.FILLED)
        cv2.line(img, (x1,y1), (x2,y2), (255,0,0), 2)
        cv2.circle(img, (cx, cy), 7, (0,0,255))


        length = math.hypot(x2-x1, y2-y1)
        # print(length)

        if length < 25:
            cv2.circle(img, (cx,cy), 7, (0,255,0), cv2.FILLED)

        # hand range = 10 - 140


        vol = np.interp(length, [10,140], [minVol, maxVol])
        print(vol)

        vol_percent = np.interp(vol, [minVol, maxVol], [0, 100])

        volume.SetMasterVolumeLevel(vol, None)

    
    cTime = time.time()
    fps = 1/(cTime-pTime)
    pTime = cTime

    cv2.putText(img, str(int(fps)), (10,30), cv2.FONT_HERSHEY_DUPLEX, 1 , (255,255,255), 1)
    cv2.putText(img, f'{int(vol_percent)}%', (10,150), cv2.FONT_HERSHEY_DUPLEX, 1 , (0,0,0), 2)


    cv2.imshow("Volume Control", img)
    cv2.waitKey(1)