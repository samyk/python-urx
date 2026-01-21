import os
import urx
from IPython import embed
import logging

if __name__ == "__main__":
    try:
        logging.basicConfig(level=logging.INFO)
        robot = urx.Robot(os.getenv('UR_HOST', 'localhost'), use_rt=True, urFirm=5.1)
        r = robot
        print("Robot object is available as robot or r")
        embed()
    finally:
        robot.close()
