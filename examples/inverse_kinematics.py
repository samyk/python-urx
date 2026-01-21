"""
Example demonstrating inverse kinematics: converting cartesian coordinates to joint angles.

Note: URScript's get_inverse_kin() cannot directly return values to Python.
This example shows:
1. How to generate URScript code for IK calculation
2. How to use IK within a URScript program
3. Alternative: Using external IK libraries
"""

import os
import urx
import logging
import math3d as m3d

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    rob = urx.Robot(os.getenv('UR_HOST', 'localhost'))
    rob.set_tcp((0, 0, 0, 0, 0, 0))
    rob.set_payload(0.5, (0, 0, 0))
    
    try:
        # Get current robot state
        current_pose = rob.getl()
        current_joints = rob.getj()
        print("Current TCP pose [x,y,z,rx,ry,rz]:", current_pose)
        print("Current joint angles [j0-j5]:", current_joints)
        
        # Define a target pose (example: move 10cm up in Z)
        target_pose = current_pose[:]
        target_pose[2] += 0.10  # Move 10cm up
        
        print("\nTarget pose [x,y,z,rx,ry,rz]:", target_pose)
        
        # Method 1: Generate URScript code for IK calculation
        print("\n=== Method 1: Generate URScript IK code ===")
        ik_script = rob.get_inverse_kin_script(target_pose, qnear=current_joints)
        print("Generated URScript code:")
        print(ik_script)
        
        # Method 2: Use IK within a URScript program that moves the robot
        print("\n=== Method 2: Calculate IK and move in joint space ===")
        print("This demonstrates IK calculation within URScript")
        
        # Create a program that calculates IK and moves to the result
        pose_str = "[{},{},{},{},{},{}]".format(
            round(target_pose[0], rob.max_float_length),
            round(target_pose[1], rob.max_float_length),
            round(target_pose[2], rob.max_float_length),
            round(target_pose[3], rob.max_float_length),
            round(target_pose[4], rob.max_float_length),
            round(target_pose[5], rob.max_float_length)
        )
        qnear_str = "[{},{},{},{},{},{}]".format(
            round(current_joints[0], rob.max_float_length),
            round(current_joints[1], rob.max_float_length),
            round(current_joints[2], rob.max_float_length),
            round(current_joints[3], rob.max_float_length),
            round(current_joints[4], rob.max_float_length),
            round(current_joints[5], rob.max_float_length)
        )
        
        # URScript program that calculates IK and moves
        prog = """def move_via_ik():
    target_pose = p{}
    qnear = {}
    try:
        q = get_inverse_kin(target_pose, qnear)
        textmsg("IK solution found: ", q)
        movej(q, a=0.5, v=0.2)
    except:
        textmsg("IK solution not found!")
    end
end
move_via_ik()""".format(pose_str, qnear_str)
        
        print("Sending program to calculate IK and move...")
        print("(Uncomment the line below to actually execute)")
        # rob.send_program(prog)
        
        # Method 3: Use Transform objects
        print("\n=== Method 3: Using Transform objects ===")
        target_transform = m3d.Transform(current_pose)
        target_transform.pos.z += 0.10
        
        ik_script_transform = rob.get_inverse_kin_script(target_transform, qnear=current_joints)
        print("IK script using Transform object:")
        print(ik_script_transform)
        
        print("\n=== Notes ===")
        print("To get IK results back to Python, you would need to:")
        print("1. Use socket_send_string() in URScript and implement socket reading")
        print("2. Use file I/O and FTP/SSH to read result files")
        print("3. Use an external IK library like 'ikpy' for offline calculations")
        print("\nFor most use cases, movel() automatically handles IK internally.")
        
    finally:
        rob.close()
