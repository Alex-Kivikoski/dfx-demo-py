import asyncio
import cv2
import math
import pygame
import numpy as np
from kettuspinner import KettuSpinner
from progressbar import ImageProgressBar
from clockspinner import ClockSpinner
from pygame.locals import *
from dfxutils.app import *
from lerp import lerp
from dfxutils.opencvhelpers import CameraReader
from pygame import Surface, gfxdraw
from kioskrequest import KioskRequest
from uiconstants import get_ui_folder
from demorenderer import DemoRenderer
defaultCam = 1

uifolder = get_ui_folder()


async def DemoAsync(screen: Surface, autonomous = False, data: KioskRequest = None):
    kettu = KettuSpinner("/Users/alexkivikoski/Documents/hfkiosk/kettuanim")
    await kettu.FadeInOut(screen,(screen.get_width()/2-kettu.width/2,screen.get_height()/2-kettu.height/2))
    results = {}
    running = True
    
    

    app = AppState()
    app.end_frame = 900
    app.number_chunks = 6
    
    renderer = DemoRenderer(app,screen)

    renderer.Start()
    
    t = 0


    while running:
        # --- get frame from cv2 ---
        if autonomous:
            step = MeasurementStep.NOT_READY
            if (t > 24): running = False
            if (t > 20): step = MeasurementStep.COMPLETED
            elif (t > 10): step = MeasurementStep.MEASURING
            elif (t > 4): step = MeasurementStep.USER_STARTED
            renderer.SetStep(step)

        t = t + 0.03
        
        percents = (t % 10)/10
        
        


        # --- event handling ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    running = False
                elif event.key == pygame.K_1:
                    renderer.SetStep(-1)
                elif event.key == pygame.K_2:
                    renderer.SetStep(MeasurementStep.NOT_READY)
                elif event.key == pygame.K_3:
                    renderer.SetStep(MeasurementStep.USER_STARTED)
                elif event.key == pygame.K_4:
                    t = 0
                    renderer.SetStep(MeasurementStep.MEASURING)
                elif event.key == pygame.K_5:
                    renderer.SetStep(MeasurementStep.WAITING_RESULTS)
                elif event.key == pygame.K_6:
                    renderer.SetStep(MeasurementStep.COMPLETED)
                elif event.key == pygame.K_7:
                    renderer.SetStep(MeasurementStep.USER_CANCELLED)
                elif event.key == pygame.K_8:
                    renderer.SetStep(MeasurementStep.FAILED)


        renderer.SetChunksSent(math.floor(percents*renderer.spinner.chunks))
        renderer.SetResults(max(0,math.floor(percents*renderer.spinner.chunks)-1))
        renderer.SetFrameNumber(percents*app.end_frame);
        renderer.RenderWithCamera()
        await asyncio.sleep(0)

    results["t"] = t
    renderer.Release()
    await renderer.FadeOut()
    return results


if __name__ == "__main__":
    pygame.init()
    W, H = 1080*0.5, 1920*0.5
    screen = pygame.display.set_mode((W,H))
    #imreader = CameraReader(1, mirror=False, fps=30, width=W,height=H)
    asyncio.run(DemoAsync(screen,True))
    pygame.quit()
