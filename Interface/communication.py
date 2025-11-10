import serial
import time
import numpy as np
from Xeryon import *
import matplotlib.pyplot as plt
import os
from datetime import datetime
import threading
import queue
import math


X_HOME = -9900
Y_HOME =  9900
Z_HOME = 4900


class Communication:
    def __init__(self, app):
        self.app = app
        self.laser = None
        self.controllerX = None
        self.controllerY = None
        self.controllerZ = None
        self.axisX = None
        self.axisY = None
        self.axisZ = None

        self._stop_event = threading.Event()
        
        # Queues for each motor's commands
        self._x_queue = queue.Queue()
        self._y_queue = queue.Queue()
        self._z_queue = queue.Queue()
        # Barrier to synchronize after each move
        self._sync_barrier = threading.Barrier(3)
        
        # Threads
        self._x_thread = None
        self._y_thread = None
        self._z_thread = None
    """
    *************************************************************************
                                  LASER SECTION
    *************************************************************************
    """
    def connect_laser(self, port=None):
        try:
            if self.laser and self.laser.is_open:
                return True  # Already connected → success
            

            if self.laser: # Close stale connection (if port exists but is closed)
                self.laser.close()
                self.laser = None

            else:
                self.laser = serial.Serial(port, 38400, timeout=1, parity=serial.PARITY_EVEN, rtscts=1)
                self.laser.write(b'enable laser') 
                time.sleep(0.5)
                response = self.laser.readline().decode().strip()  

                if response == "laser is enable":
                    return True
                
                else:
                    self.laser.close()
                    self.laser = None
                    return False  # Invalid response

        except Exception as e:
            return False



    def set_laser_current(self, laser_current):

        if self.laser and self.laser.is_open:
            command = f"set laser max current {laser_current}"
            self.laser.write(command.encode())
            time.sleep(0.5)
            response = self.laser.readline().decode().strip() #strip cut out the \n

            expected_response = f"laser max current set to {laser_current} mA"
            if(response == expected_response):
                #self.app.log_message(f"Laser current set to {laser_current} mA")
                print(f"{response}")
                return True
            
            else:
                return False

        else:
            #self.app.log_message("Laser is not connected. Cannot send Laser current.")
            return False




    def set_led_current(self, led_current):

        if self.laser and self.laser.is_open:       
            command = f"set laser min current {led_current}"
            self.laser.write(command.encode())
            time.sleep(0.5)
            response = self.laser.readline().decode().strip() #strip cut out the \n

            expected_response = f"laser min current set to {led_current} mA"
            if(response == expected_response):
                #self.app.log_message(f"Led current set to {led_current} mA")
                return True
            
            else:
                return False

        else:
            #self.app.log_message("Laser is not connected. Cannot send Laser current.")
            return False
        


    def activate_laser(self):
        try:
            if self.laser and self.laser.is_open:
                command = "turn on laser"
                self.laser.write(command.encode())
                time.sleep(0.5)
                response = self.laser.readline().decode().strip() 

            if(response == "laser activated with success"):
                #self.app.log_message("laser activated with success")
                return True
            
            else:
                return False
            
        except Exception as e:
           # self.app.log_message(f"Error activating laser: {e}")
            return False



    def deactivate_laser(self):
        try:
            if self.laser and self.laser.is_open:
                command = "turn off laser"
                self.laser.write(command.encode())
                time.sleep(0.5)
                response = self.laser.readline().decode().strip() 

            if(response == "laser deactivated with success"):
                #self.app.log_message("laser deactivated with success")
                return True
            
            else:
                if(response == "command not process : alarm is active"):
                   # self.app.log_message("command not process : alarm is active")
                   return False
                else:
                   # self.app.log_message("Unexpected response from laser")
                    return False
            
        except Exception as e:
            #self.app.log_message(f"Error deactivating laser: {e}")
            return False



    def disable_laser(self):
        self.laser.write(b"disable laser")
        time.sleep(0.5)
        response = self.laser.readline().decode().strip() #strip cut out the \n

        if(response == "laser is disable"):
            #self.app.log_message("laser is disable")
            return True
        
        else:
            if(response == "command not process : alarm is active"):
               # self.app.log_message("command not process : alarm is active")
               return False
            else:
               # self.app.log_message("Unexpected response from laser")
                return False


    def enable_laser(self, port=None):
        try:
            """
            if self.laser and self.laser.is_open:
                print("Laser is already connected!")
                self.app.log_message("laser is already connected")
                return True
            """  
            # else:

            if self.laser.is_open:
                self.laser.write(b'enable laser') 
                time.sleep(0.5)
                response = self.laser.readline().decode().strip()  # strip removes the \n

                if response == "laser is enable":
                    #self.app.log_message(f"{response}")
                    return True
                else:
                    if response == "command not process : alarm is active":
                        #self.app.log_message("command not process : alarm is active")
                        return False
                    return False
            else:
                #self.app.log_message("Failed to open serial port for laser")
                return False

        except Exception as e:
            #self.app.log_message(f"Failed to connect to laser: {e}")
            return False
        




    """
    *************************************************************************
                                  MOTOR SECTION
    *************************************************************************
    """

    def connect_motors(self, port_x=None, port_y=None, port_z=None):
        connected = False

        try:
    
            if port_x:
                if not (self.controllerX and self.axisX and self.axisX.isEncoderValid()):
                    self.controllerX = Xeryon(port_x, 115200)
                    self.axisX = self.controllerX.addAxis(Stage.XLS_78, "X")
                    self.controllerX.start(stagefile='X')
                    connected = True

            if port_y: 
                if not (self.controllerY and self.axisY and self.axisY.isEncoderValid()):
                    self.controllerY = Xeryon(port_y, 115200)
                    self.axisY = self.controllerY.addAxis(Stage.XLS_78, "Y")
                    self.controllerY.start(stagefile='Y')
                    connected = True

            if port_z:

                if not (self.controllerZ and self.axisZ and self.axisZ.isEncoderValid()):
                    self.controllerZ = Xeryon(port_z, 115200)
                    self.axisZ = self.controllerZ.addAxis(Stage.XLS_78, "Z")
                    self.controllerZ.start(stagefile='Z')
                    connected = True

            return connected

        except Exception as e:
            print(f"Failed to connect to motors: {e}")
            return False



    def motorXfindIndex(self):
        return self.axisX.findIndex()
    
    #return true if the encoder is valid
    def motorXResetEncoder(self):
        self.axisX.reset()
        if(self.axisX.isEncoderError):
            return False
        else:
            return True
        
    def motorXRecover(self):
        self.controllerX.reset()


    def motorYfindIndex(self):
        return self.axisY.findIndex()
    
    def motorYResetEncoder(self):
        self.axisY.reset()
        if(self.axisY.isEncoderError):
            return False
        else:
            return True
        
    def motorYRecover(self):
        self.controllerY.reset()


    def motorZfindIndex(self):
        return self.axisZ.findIndex(direction=1)
    
    def motorZResetEncoder(self):
        self.axisZ.reset()
        if(self.axisZ.isEncoderError):
            return False
        else:
            return True
        
    def motorZRecover(self):
        self.controllerZ.reset()



    def convert_units(self, value, from_unit, to_unit):
        """Convert between different metric units"""
        conversion_factors = {"mm": 1, "um": 1e-3, "nm": 1e-6, "mm/s": 1, "um/s": 1e-3, "nm/s": 1e-6}
        converted_value = value * conversion_factors[from_unit] / conversion_factors[to_unit]
        return round(converted_value,9)




    def set_motion_parameters_motorX(self, position, pos_units, speed):
        try:
    
            if(pos_units == "mm"):
                self.axisX.setUnits(Units.mm)
            if(pos_units == "um"):
                self.axisX.setUnits(Units.mu)
            if(pos_units == "nm"):
                self.axisX.setUnits(Units.nm)
            
            #converted_speed = self.convert_units(float(speed), speed_units, pos_units + "/s")
            self.axisX.setSpeed(speed)

            self.axisX.setDPOS(float(position))
            
            return self.axisX.isPositionReached()
        
        except (ValueError, KeyError) as e:
            print(f"Error in motor parameters: {str(e)}")
            return False

    def set_motion_parameters_motorY(self, position, pos_units, speed):
        try:
    
            if(pos_units == "mm"):
                self.axisY.setUnits(Units.mm)
            if(pos_units == "um"):
                self.axisY.setUnits(Units.mu)
            if(pos_units == "nm"):
                self.axisY.setUnits(Units.nm)
            
            #converted_speed = self.convert_units(float(speed), speed_units, pos_units + "/s")
            self.axisY.setSpeed(speed)
            self.axisY.setDPOS(float(position))
            
            return True
        
        except (ValueError, KeyError) as e:
            print(f"Error in motor parameters: {str(e)}")
            return False

    def set_motion_parameters_motorZ(self, position, pos_units, speed):
        try:
    
            if(pos_units == "mm"):
                self.axisZ.setUnits(Units.mm)
            if(pos_units == "um"):
                self.axisZ.setUnits(Units.mu)
            if(pos_units == "nm"):
                self.axisZ.setUnits(Units.nm)
            
            #converted_speed = self.convert_units(float(speed), speed_units, pos_units + "/s")
            self.axisZ.setSpeed(speed)
            self.axisZ.setDPOS(float(position))
            
            return True
        
        except (ValueError, KeyError) as e:
            print(f"Error in motor parameters: {str(e)}")
            return False
        

        
    def motorXToHome(self):
        self.axisX.setUnits(Units.mu)
        self.axisX.setSpeed(15000)
        self.axisX.setDPOS(X_HOME)
    
    def motorYToHome(self):
        self.axisY.setUnits(Units.mu)
        self.axisY.setSpeed(15000)
        self.axisY.setDPOS(Y_HOME)
    
    def motorZToHome(self):
        self.axisZ.setUnits(Units.mu)
        self.axisZ.setSpeed(15000)
        self.axisZ.setDPOS(Z_HOME)


    """
    *************************************************************************
                                  PROGRAM
    *************************************************************************
    """

    def start(self):
        """Start motor threads for X, Y, and Z."""
        if ((self._x_thread is None or not self._x_thread.is_alive()) and
            (self._y_thread is None or not self._y_thread.is_alive()) and
            (self._z_thread is None or not self._z_thread.is_alive())):
            self._stop_event.clear()
            self._x_thread = threading.Thread(target=self._move_x)
            self._y_thread = threading.Thread(target=self._move_y)
            self._z_thread = threading.Thread(target=self._move_z)
            self._x_thread.start()
            self._y_thread.start()
            self._z_thread.start()

    def stop(self):
        """Stop all motor threads and wait for completion."""
        self._stop_event.set()
        if self._x_thread and self._x_thread.is_alive():
            self._x_thread.join()
        if self._y_thread and self._y_thread.is_alive():
            self._y_thread.join()
        if self._z_thread and self._z_thread.is_alive():
            self._z_thread.join()

            

    def _move_x(self):
        """Thread function for X axis motor"""
        while not self._stop_event.is_set():
            try:
                x = self._x_queue.get(timeout=0.1)

                self.axisX.setDPOS(value=x, forceWaiting=True)

                current_x = self.axisX.getEPOS()
                # (Assume __isWithinTol is a function you can use here, or use a similar comparison.)
                while ( abs(current_x - x) > 3 ):
                    #print(f"X: Position not reached (current: {current_x}, commanded: {x}). Resending command.")
                    self.axisX.setDPOS(value=x, forceWaiting=True)
                    current_x = self.axisX.getEPOS()

                self._sync_barrier.wait()  # Wait for Y to finish
                self._x_queue.task_done()
            except (queue.Empty, threading.BrokenBarrierError):
                continue

    def _move_y(self):
        """Thread function for Y axis motor"""
        while not self._stop_event.is_set():
            try:
                y=self._y_queue.get(timeout=0.1)

                current_y = self.axisY.getEPOS()
                # (Assume __isWithinTol is a function you can use here, or use a similar comparison.)
                while ( abs(current_y - y) > 3 ):
                    #print(f"Y: Position not reached (current: {current_y}, commanded: {y}). Resending command.")
                    self.axisY.setDPOS(value=y, forceWaiting=True)
                    current_y = self.axisY.getEPOS()

                self._sync_barrier.wait()  # Wait for X to finish
                self._y_queue.task_done()
            except (queue.Empty, threading.BrokenBarrierError):
                continue


    def _move_z(self):
        """Thread function for Z axis motor."""
        while not self._stop_event.is_set():
            try:
                z = self._z_queue.get(timeout=0.1)

                current_z = self.axisZ.getEPOS()
                # (Assume __isWithinTol is a function you can use here, or use a similar comparison.)
                while ( abs(current_z - z) > 3 ):
                    #print(f"Z: Position not reached (current: {current_z}, commanded: {z}). Resending command.")
                    self.axisZ.setDPOS(value=z, forceWaiting=True)
                    current_z = self.axisZ.getEPOS()

                self._sync_barrier.wait()
                self._z_queue.task_done()
            except (queue.Empty, threading.BrokenBarrierError):
                continue


    def send_command(self, x, y, z):
        """Send commands to both motors"""
        if not self._stop_event.is_set():
            #print(f"Im going to {x}, {y}, {z}")
            self._y_queue.put(y)
            self._x_queue.put(x)
            self._z_queue.put(z)





    def motorGoButton(self, filename="litho_commands.txt"):
        """Process file commands with synchronized motors."""

        self.axisX.setUnits(Units.mu)  # microns
        self.axisY.setUnits(Units.mu)
        self.axisZ.setUnits(Units.mu)
        self.axisX.setSpeed(1000)
        self.axisY.setSpeed(1000)
        self.axisZ.setSpeed(1000)

        self.axisX.findIndex()
        self.axisY.findIndex()
        self.axisZ.findIndex()

        self.start() 

        timeStart = None  # Initialize timer

        with open(filename, "r") as file:
            for line in file:
                line = line.strip()
                if self._stop_event.is_set():
                    break
                
                
                if line.startswith("LC "):  # Example: "LC 120"
                    _, value_str = line.split()
                    laserCurrent = int(value_str)
                    self.set_laser_current(laserCurrent)

                elif line == "LASER_ON":
                    self._x_queue.join()
                    self._y_queue.join()
                    self._z_queue.join()
                    #self._sync_barrier.reset()  # Reset sync state
                    self.activate_laser()

                    timeStart = time.time()

                    print("LASER_ON")
                
                elif line == "LASER_OFF":
                    self._x_queue.join()
                    self._y_queue.join()
                    self._z_queue.join()

                    start_time = time.time()
                    while not self.deactivate_laser():
                        # Add safety timeout (5 seconds example)
                        if time.time() - start_time > 5:
                            print("Error: Laser deactivation timeout!")
                            break
                        time.sleep(0.1)  # Prevent busy waiting
                    time.sleep(0.1) 
                    print("LASER_OFF")

                    elapsed = time.time() -timeStart
                    print(f"\nLASER ON DURATION ---------------------------: {elapsed:.3f} seconds")
                
                elif line.startswith("#") or not line:
                    continue
                
                else:
                    try:
                        # Parse: x, y, z, speed_x, speed_y, speed_z
                        x, y, z, sx, sy, sz = map(float, line.split(','))

                        self.axisX.setSpeed(sx)
                        self.axisY.setSpeed(sy)
                        self.axisZ.setSpeed(sz)
                        #print(f"\n\nMy speed x={sx}, y={sy}, z={sz} ")
                        self.send_command(x, y, z)

                        self._x_queue.join()
                        self._y_queue.join()
                        self._z_queue.join()


                    except ValueError:
                        print(f"Invalid command: {line}")

        self.stop()
        self.motorXToHome()
        self.motorYToHome()
        self.motorZToHome()





    def mm_to_microns(self, value_mm):
        """Convert millimeters to microns."""
        return value_mm * 1000


    def calculateSpeed(self, x1=0, x2=0, y1=0, y2=0, z1=0, z2=0, speed_um=1000):
        # Convert speed to microns/sec

        dx = abs(x2 - x1)
        dy = abs(y2 - y1)
        dz = abs(z2 - z1)

        distance = math.hypot(dx, dy)
        if distance == 0:
            return (0.0, 0.0, 0.0)

        # Timeline for full move
        timeline = distance / speed_um

        speedX = dx / timeline
        speedY = dy / timeline
        speedZ = dz / timeline
     
        if speedX==0: speedX=1000
        if speedY==0: speedY=1000
        if speedZ==0: speedZ=1000

        return (round(speedX, 1), round(speedY, 1), round(speedZ,1))



    

    def generateRetangle(self, start_x=0, start_y=0, width=1, thickness=1, Zheight=0.7, speed=1, filename="litho_commands.txt"):
        x1        = self.mm_to_microns(start_x)
        y1        = self.mm_to_microns(start_y)
        width     = self.mm_to_microns(width)
        thickness = self.mm_to_microns(thickness)
        Zheight   = self.mm_to_microns(Zheight)
        speed     = self.mm_to_microns(speed)  

        x2 = x1 + width
        y2 = y1 + thickness

        #(x1,y1)..................(x2,y1)
        #   .                        .
        #   .                        .
        #(x1,y2)..................(x2,y2)

        path = []
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        line_id = f"line_{timestamp}"
        path.append(f"#{line_id}")


        # last_pos = self.getLastPosition(filename)
        # if last_pos:  # If file has previous commands
        #     last_x, last_y, last_z = last_pos
        #     if (last_x, last_y, last_z) != (x1, y1, Zheight):  # Only move if not already at start
        #         sx, sy, sz = self.calculateSpeed(x1=last_x, x2=x1, y1=last_y, y2=y1, z1=last_z, z2=Zheight, speed_um=speed)
        #         path.append(f"{x1:.1f},{y1:.1f},{Zheight:.1f},{sx},{sy}, {sz}")

        # else:  # Assume origin (0,0)
        #     if (0,0) != (x1,y1):
        #         sx, sy, sz = self.calculateSpeed(x1=0, x2=x1, y1=0, y2=y1, z1=0, z2=Zheight, speed_um=speed)
        #         path.append(f"{x1:.1f},{y1:.1f},{Zheight:.1f},{sx},{sy}, {sz}")
        sx=1000
        sy=1000
        sz=1000
        path.append(f"{x1:.1f},{y1:.1f},{Zheight:.1f},{sx},{sy}, {sz}")

        path.append("LASER_ON")

        sx, sy, sz = self.calculateSpeed(x1=x1, x2=x2, y1=y1, y2=y1, speed_um=speed)
        path.append(f"{x2:.1f},{y1:.1f},{Zheight:.1f},{sx},{sy}, {sz}")

        sx, sy, sz = self.calculateSpeed(x1=x2, x2=x2, y1=y1, y2=y2, speed_um=speed)
        path.append(f"{x2:.1f},{y2:.1f},{Zheight:.1f},{sx},{sy}, {sz}")

        sx, sy, sz = self.calculateSpeed(x1=x2, x2=x1, y1=y2, y2=y2, speed_um=speed)
        path.append(f"{x1:.1f},{y2:.1f},{Zheight:.1f},{sx},{sy}, {sz}")

        sx, sy, sz = self.calculateSpeed(x1=x1, x2=x1, y1=y2, y2=y1, speed_um=speed)
        path.append(f"{x1:.1f},{y1:.1f},{Zheight:.1f},{sx},{sy}, {sz}")

        path.append("LASER_OFF")

        # Write to file (append mode)
        with open(filename, 'a') as f:
            f.write("\n".join(path) + "\n")
        
        return path



    def generateLine(self, start_x=0, start_y=0, end_x=1, end_y=1, ZheightStart=0.7, ZheightEnd=0.7, speed=1, Lcurrent=20, filename="litho_commands.txt"):
        x1             = self.mm_to_microns(start_x)
        y1             = self.mm_to_microns(start_y)
        x2             = self.mm_to_microns(end_x)
        y2             = self.mm_to_microns(end_y)
        ZheightStart   = self.mm_to_microns(ZheightStart)
        ZheightEnd     = self.mm_to_microns(ZheightEnd)
        speed          = self.mm_to_microns(speed)  


        path = []
        path.append(" ")
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        line_id = f"line_{timestamp}"
        path.append(f"#{line_id}")


        sx = 5000
        sy = 5000
        sz = 5000

        path.append(f"{x1:.1f},{y1:.1f},{ZheightStart:.1f},{sx},{sy},{sz}")
        """
        last_pos = self.getLastPosition(filename)
        if last_pos:  # If file has previous commands
            last_x, last_y, last_z = last_pos
            if (last_x, last_y, last_z) != (x1, y1, ZheightStart):  # Only move if not already at start
                sx, sy, sz = self.calculateSpeed(x1=last_x, x2=x1, y1=last_y, y2=y1, z1=last_z, z2=ZheightStart, speed_um=speed)
                path.append(f"{x1:.1f},{y1:.1f},{ZheightStart:.1f},{sx},{sy},{sz}")

        else:
            sx, sy, sz = self.calculateSpeed(x1=X_HOME, x2=x1, y1=Y_HOME, y2=y1, z1=Z_HOME, z2=ZheightStart, speed_um=speed)
            path.append(f"{x1:.1f},{y1:.1f},{ZheightEnd:.1f},{sx},{sy},{sz}")
        """

        path.append(f"LC {Lcurrent}")

        path.append("LASER_ON")

        sx, sy, sz = self.calculateSpeed(x1=x1, x2=x2, y1=y1, y2=y2, z1=ZheightStart, z2=ZheightEnd, speed_um=speed)
        path.append(f"{x2:.1f},{y2:.1f},{ZheightEnd:.1f},{sx},{sy},{sz}")

        path.append("LASER_OFF")

        # Write to file (append mode)
        with open(filename, 'a') as f:
            f.write("\n".join(path) + "\n")
        
        return path


    def generateCurve(self, start_x=0, start_y=0, end_x=1, end_y=1, ZheightStart=0.7, ZheightEnd=0.7, speed=1, numPoints=200, curvature=0, filename="litho_commands.txt"):
        # Convert to microns
        start_x = self.mm_to_microns(start_x)
        start_y = self.mm_to_microns(start_y)
        end_x   = self.mm_to_microns(end_x)
        end_y   = self.mm_to_microns(end_y)
        ZheightStart = self.mm_to_microns(ZheightStart)
        ZheightEnd   = self.mm_to_microns(ZheightEnd)
        speed        = self.mm_to_microns(speed)

        path = []
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        curve_id = f"curve_{timestamp}"
        path.append(f"#{curve_id}")

        # Check and go to start if needed
        last_pos = self.getLastPosition(filename)
        if last_pos:
            last_x, last_y, last_z = last_pos
            if (last_x, last_y, last_z) != (start_x, start_y, ZheightStart):
                sx, sy, sz = self.calculateSpeed(last_x, start_x, last_y, start_y, last_z, ZheightStart, speed)
                path.append(f"{start_x:.1f},{start_y:.1f},{ZheightStart:.1f},{sx},{sy},{sz}")
        else:
            sx, sy, sz = self.calculateSpeed(x1=X_HOME, x2=start_x, y1=Y_HOME, y2=start_y, z1=Z_HOME, z2=ZheightStart, speed_um=speed)
            path.append(f"{start_x:.1f},{start_y:.1f},{ZheightEnd:.1f},{sx},{sy},{sz}")

        # Bézier control point
        dx, dy = end_x - start_x, end_y - start_y
        mid = ((start_x + end_x) / 2, (start_y + end_y) / 2)
        length = np.hypot(dx, dy)
        if length == 0:
            print("Start and end points are the same, skipping curve.")
            return

        perp_x = -dy / length
        perp_y = dx / length
        ctrl_offset = curvature * length
        ctrl_x = mid[0] + perp_x * ctrl_offset
        ctrl_y = mid[1] + perp_y * ctrl_offset

        # Interpolate points
        t_values = np.linspace(0, 1, numPoints)
        path.append("LASER_ON")

        for t in t_values:
            x = (1 - t)**2 * start_x + 2 * (1 - t) * t * ctrl_x + t**2 * end_x
            y = (1 - t)**2 * start_y + 2 * (1 - t) * t * ctrl_y + t**2 * end_y
            z = (1 - t) * ZheightStart + t * ZheightEnd

            if t == 0:
                continue  # Already moved to start point

            # Estimate speed between this and previous point
            prev_t = t - (1 / numPoints)
            prev_x = (1 - prev_t)**2 * start_x + 2 * (1 - prev_t) * prev_t * ctrl_x + prev_t**2 * end_x
            prev_y = (1 - prev_t)**2 * start_y + 2 * (1 - prev_t) * prev_t * ctrl_y + prev_t**2 * end_y
            prev_z = (1 - prev_t) * ZheightStart + prev_t * ZheightEnd

            sx, sy, sz = self.calculateSpeed(prev_x, x, prev_y, y, prev_z, z, speed)
            path.append(f"{x:.1f},{y:.1f},{z:.1f},{sx},{sy},{sz}")

        path.append("LASER_OFF")

        with open(filename, 'a') as f:
            f.write("\n".join(path) + "\n")

        return path






    def getLastPosition(self, filename="litho_commands.txt"):
        """Read last coordinates from file"""
        try:
            with open(filename, 'r') as f:
                lines = [line.strip() for line in f if line.strip()]
            
            # Find last valid coordinate line
            for line in reversed(lines):
                if line.startswith("#") or line.startswith('LC') or line in ("LASER_ON", "LASER_OFF"):
                    continue
                try:
                    parts = line.split(',')
                    return tuple(float(x) for x in parts[:3])  # (x,y,z)
                except (ValueError, IndexError):
                    continue
        except FileNotFoundError:
            pass
        return None



    def deleteCurves(self, filename="litho_commands.txt"):
        """Clears all curves from file"""
        with open(filename, 'w') as f:
            f.write("# Lithography Project\n# Format: LASER_ON,points,LASER_OFF\n\n")





    def showCurves(self, filename="litho_commands.txt"):
        """Simulates lithography path with diagonal movement support"""
        x_positions = []
        y_positions = []
        laser_states = []
        current_pos = (None, None)  # (x, y)
        laser_on = False
        
        with open(filename, "r") as file:
            for line in file:
                line = line.strip()
                if not line or line.startswith('#') or line.startswith('LC'):
                    continue

                # Handle laser commands
                if line == "LASER_ON":
                    laser_on = True
                    continue
                elif line == "LASER_OFF":
                    laser_on = False
                    continue

                # Process movement commands

                try:
                    parts = line.split(',')
                    x = float(parts[0])
                    y = float(parts[1])
                    # z and speeds ignored for visualization
                    
                    # Record positions with laser state
                    if current_pos != (None, None):
                        # Add transition between points
                        x_positions.extend([current_pos[0], x])
                        y_positions.extend([current_pos[1], y])
                        laser_states.extend([laser_on, laser_on])
                    
                    current_pos = (x, y)
                    
                except (ValueError, IndexError):
                    print(f"Skipping invalid line: {line}")
                    continue

        # Create plot with proper diagonal representation
        plt.figure(figsize=(10, 6))
        plt.title("Actual Motor Path with Parallel Movement")
        plt.xlabel("X Position (μm)")
        plt.ylabel("Y Position (μm)")
        plt.grid(True, alpha=0.3)
        
        # Plot segments with laser state coloring
        prev_x = None
        prev_y = None
        segment_color = 'gray'
        
        for x, y, laser in zip(x_positions, y_positions, laser_states):
            if prev_x is not None:
                # Draw direct line between consecutive points
                color = 'red' if laser else 'gray'
                plt.plot([prev_x, x], [prev_y, y], 
                        color=color, 
                        linewidth=2,
                        solid_capstyle='round')
            
            prev_x, prev_y = x, y
        
        plt.axis('equal')
        plt.show()