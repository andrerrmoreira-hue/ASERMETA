import customtkinter as ctk
import time
import re
import serial.tools.list_ports
from communication import Communication
from communication import X_HOME, Y_HOME, Z_HOME
from basicGeometriesGUI import BasicGeometriesGUI



class DLWApp:
    def __init__(self, root):
        self.root = root
        self.root.title("DLW System Communication")
        self.root.geometry("1600x750")  # Fixed window size
        ctk.set_appearance_mode("black")
        ctk.set_default_color_theme("blue")

        self.comms = Communication(self)
        self.create_widgets()    


        self.connected_ports = set()  # Track ports already connected
        self.device_serial_map = {
            "X": "85437343839351C030F0",
            "Y": "85437343839351F01111",
            "Z": "34338313638351D09070",
            "Laser": "426130493034"
        }

       # self.root.after(1000, self.auto_refresh_ports)
        self.auto_refresh_ports()



    """
    *************************************************************************
                                GUI
    *************************************************************************
    """

    def create_widgets(self):

        main_frame = ctk.CTkFrame(self.root, fg_color="#1e1e1e")
        main_frame.pack(fill=ctk.BOTH, expand=True)


        #COM frame
        self.comm_frame = ctk.CTkFrame(main_frame, width=380, height=180)
        self.comm_frame.place(x=10, y=10)
        self.create_com_frame()

        #Laser Control Frame
        self.laser_frame = ctk.CTkFrame(main_frame, width=380, height=500)
        self.laser_frame.place(x=10, y=200)
        self.create_laser_frame()

        #motors
        self.motor_frame = ctk.CTkFrame(main_frame, width=500, height=600)
        self.motor_frame.place(x=380, y=10)
        self.create_motor_frame()

        #messages
        #self.message_frame = ctk.CTkFrame(main_frame, width=300, height=100)
        #self.message_frame.place(x=10, y=620)
        #self.create_message_frame()

        #program
        self.program_frameV2 = ctk.CTkFrame(main_frame, width=380, height=600)
        self.program_frameV2.place(x=1150, y=10)
        self.basic_geometries = BasicGeometriesGUI(self.program_frameV2, self.comms)








    """
    *************************************************************************
                                  COM SECTION
    *************************************************************************
    """

    def create_com_frame(self):
        # Main communication frame (already created and placed)
        self.comm_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)  # 4 columns
        self.comm_frame.grid_rowconfigure((0, 1, 2, 3, 4), weight=1)  # 5 rows

        # Title
        title_label = ctk.CTkLabel(self.comm_frame, text="Status", font=("Arial", 14, "bold"))
        title_label.grid(row=0, column=0, columnspan=4, pady=(0, 10))

        connection_label = ctk.CTkLabel(self.comm_frame, text="Connection",font=("Arial", 12, "bold"))
        connection_label.grid(row=2, column=1, sticky="w")
        findIndex_label = ctk.CTkLabel(self.comm_frame, text="Index Found",font=("Arial", 12, "bold"))
        findIndex_label.grid(row=3, column=1, sticky="w")
        ready_label = ctk.CTkLabel(self.comm_frame, text="Ready",font=("Arial", 12, "bold"))
        ready_label.grid(row=4, column=1, sticky="w")

        X_label = ctk.CTkLabel(self.comm_frame, text="   X   ",font=("Arial", 12, "bold"))
        X_label.grid(row=1, column=2)
        self.X_connection = ctk.CTkLabel(self.comm_frame, text="●", text_color="#013220", font=("Arial", 18))
        self.X_connection.grid(row=2, column=2)
        self.X_find_Index = ctk.CTkLabel(self.comm_frame, text="●", text_color="#013220", font=("Arial", 18))
        self.X_find_Index.grid(row=3, column=2)
        self.X_ready = ctk.CTkLabel(self.comm_frame, text="●", text_color="#013220", font=("Arial", 18))
        self.X_ready.grid(row=4, column=2)

        Y_label = ctk.CTkLabel(self.comm_frame, text="Y   ",font=("Arial", 12, "bold"))
        Y_label.grid(row=1, column=3)
        self.Y_connection = ctk.CTkLabel(self.comm_frame, text="●", text_color="#013220", font=("Arial", 18))
        self.Y_connection.grid(row=2, column=3)
        self.Y_find_Index = ctk.CTkLabel(self.comm_frame, text="●", text_color="#013220", font=("Arial", 18))
        self.Y_find_Index.grid(row=3, column=3)
        self.Y_ready = ctk.CTkLabel(self.comm_frame, text="●", text_color="#013220", font=("Arial", 18))
        self.Y_ready.grid(row=4, column=3)

        Z_label = ctk.CTkLabel(self.comm_frame, text="   Z   ",font=("Arial", 12, "bold"))
        Z_label.grid(row=1, column=4)
        self.Z_connection = ctk.CTkLabel(self.comm_frame, text="●", text_color="#013220", font=("Arial", 18))
        self.Z_connection.grid(row=2, column=4)
        self.Z_find_Index = ctk.CTkLabel(self.comm_frame, text="●", text_color="#013220", font=("Arial", 18))
        self.Z_find_Index.grid(row=3, column=4)
        self.Z_ready = ctk.CTkLabel(self.comm_frame, text="●", text_color="#013220", font=("Arial", 18))
        self.Z_ready.grid(row=4, column=4)

        laser_label = ctk.CTkLabel(self.comm_frame, text="Laser",font=("Arial", 12, "bold"))
        laser_label.grid(row=1, column=5)
        self.laser_connection = ctk.CTkLabel(self.comm_frame, text="●", text_color="#013220", font=("Arial", 18))
        self.laser_connection.grid(row=2, column=5)
        self.laser_ready = ctk.CTkLabel(self.comm_frame, text="●", text_color="#013220", font=("Arial", 18))
        self.laser_ready.grid(row=4, column=5)



    def refresh_ports(self):
        """Auto-connect new COM ports and update status indicators"""
        current_ports = {p.device: p for p in serial.tools.list_ports.comports()}
        new_ports = [p for p in current_ports.values() if p.device not in self.connected_ports]

        for port in new_ports:
            # X Motor

            if (port.vid == 0x04D8 and port.pid == 0xEF4A and port.serial_number == self.device_serial_map["Z"]):
                
                ZconnectSucess = self.comms.connect_motors(port_z=port.device)
                if ZconnectSucess:
                    self.connected_ports.add(port.device)
                    self.Z_connection.configure(text_color="#00FF00")
                    time.sleep(0.5)
                    ZfindIndexSucess = self.comms.motorZfindIndex()
                    time.sleep(0.5)

                    if(ZfindIndexSucess):
                        self.Z_find_Index.configure(text_color="#00FF00")    
                    
                    if ZfindIndexSucess  and ZconnectSucess:
                        self.Z_ready.configure(text_color="#00FF00")   
                        self.comms.set_motion_parameters_motorZ(Z_HOME, "um", 10000)

            elif (port.vid == 0x04D8 and port.pid == 0xEF4A and port.serial_number == self.device_serial_map["X"]):
                
                XconnectSucess = self.comms.connect_motors(port_x=port.device)
                if XconnectSucess:
                    self.connected_ports.add(port.device)
                    self.X_connection.configure(text_color="#00FF00")
                    time.sleep(0.5)
                    XfindIndexSucess = self.comms.motorXfindIndex()
                    time.sleep(0.5)

                    if(XfindIndexSucess):
                        self.X_find_Index.configure(text_color="#00FF00")
                    
                    if XfindIndexSucess  and XconnectSucess:
                        self.X_ready.configure(text_color="#00FF00")   
                        self.comms.set_motion_parameters_motorX(X_HOME, "um", 10000)


            elif (port.vid == 0x04D8 and port.pid == 0xEF4A and port.serial_number == self.device_serial_map["Y"]):
                
                YconnectSucess = self.comms.connect_motors(port_y=port.device)
                if YconnectSucess:
                    self.connected_ports.add(port.device)
                    self.Y_connection.configure(text_color="#00FF00")
                    time.sleep(0.5)
                    YfindIndexSucess = self.comms.motorYfindIndex()
                    time.sleep(0.5)

                    if(YfindIndexSucess):
                        self.Y_find_Index.configure(text_color="#00FF00")
                    
                    if YfindIndexSucess  and YconnectSucess:
                        self.Y_ready.configure(text_color="#00FF00")   
                        self.comms.set_motion_parameters_motorY(Y_HOME, "um", 10000)


            elif (port.vid == 0x0483 and port.pid == 0x5740 and port.serial_number == self.device_serial_map["Laser"]):

                success = self.comms.connect_laser(port.device)
                if success:
                    self.connected_ports.add(port.device)
                    self.laser_connection.configure(text_color="#00FF00")
                    self.laser_ready.configure(text_color="#00FF00")


    def auto_refresh_ports(self):
        self.refresh_ports()            # Update COM port list
        self.root.after(3000, self.auto_refresh_ports)  # Reschedule after 5000ms (5 seconds)


        # def connect_device(self, device):
        #     """Attempt to connect the selected device."""
        #     port = getattr(self, f"{device}_dropdown").get()

        #     if not port or port == "No Ports":
        #         print(f"Select a valid port for {device} first!")
        #         return
        #     status_label = getattr(self, f"{device}_status")  # This will always exist now

        #     success = False
        #     if device == "Laser":
        #         success = self.comms.connect_laser(port)
                
        #     elif device == "X":
        #         success = self.comms.connect_motors(port_x=port)
        #     elif device == "Y":
        #         success = self.comms.connect_motors(port_y=port)
        #     elif device == "Z":
        #         success = self.comms.connect_motors(port_y=port)

        #     #status_label = getattr(self, f"{device}_status")
        #     if success:
        #         status_label.configure(text_color="#00FF00")  
        #     else:
        #         status_label.configure(text_color="#013220")    




    """
    *************************************************************************
                                  LASER SECTION
    *************************************************************************
    """

    def create_laser_frame(self):
        title_label_laser_config = ctk.CTkLabel(self.laser_frame, text="Laser", font=("Arial", 14, "bold"))
        title_label_laser_config.grid(row=0, column=0, pady=10, sticky="nsew")
        self.laser_frame.grid_columnconfigure(0, weight=1)  # Allow column 0 to expand, center the label


        section_frame_set_laser_current = ctk.CTkFrame(self.laser_frame,fg_color="transparent")
        section_frame_set_laser_current.grid(row=1, column=0, padx=10, pady=5, sticky="w")

        label_fslc = ctk.CTkLabel(section_frame_set_laser_current, text="Current Configuration", font=("Segoe UI", 13, "bold"))
        label_fslc.grid(row=1, column = 0, sticky="w", padx=10, pady=5)     

        label_lc = ctk.CTkLabel(section_frame_set_laser_current, text="Laser Current (mA):", font=("Segoe UI", 13))
        label_lc.grid(row=2, column = 0, sticky="w", padx=10, pady=5)

        self.laser_current_var = ctk.DoubleVar(value=0)
        self.laser_current_slider = ctk.CTkSlider(section_frame_set_laser_current, width=100, from_=15, to=50, command=self.update_laser_current_display)
        self.laser_current_slider.grid(row=2, column=0, padx=(60,0), pady=5)

        self.laser_current_entry = ctk.CTkEntry(section_frame_set_laser_current, font=("Segoe UI", 15), width=60)
        self.laser_current_entry.bind("<Return>", self.update_laser_current_slide)
        self.laser_current_entry.grid(row=2, column=0, padx=(240,0), pady=5)


        label_lec = ctk.CTkLabel(section_frame_set_laser_current, text="Led Current (mA):", font=("Segoe UI", 13))
        label_lec.grid(row=3, column = 0, sticky="w", padx=10, pady=5)

        self.led_current_var = ctk.DoubleVar(value=0)
        self.led_current_slider = ctk.CTkSlider(section_frame_set_laser_current, width=150, from_=0, to=50, variable=self.led_current_var, command=self.update_led_current_display)
        self.led_current_slider.grid(row=3, column=0, padx=(130,10), pady=5)

        self.led_current_value_label = ctk.CTkLabel(section_frame_set_laser_current, text=f"{self.led_current_var.get():.1f} mA")
        self.led_current_value_label.configure(text=f"{self.led_current_var.get():.1f} mA")
        self.led_current_value_label.grid(row=3, column=1, pady=5,sticky="w")

        self.actualizeCurrentButton = ctk.CTkButton(section_frame_set_laser_current, font=("Segoe UI", 13), text="SET", width=100, command=self.updateCurrentValue)
        self.actualizeCurrentButton.grid(row=4, column=0, padx=(10,0), pady=5, sticky="w")
        

        self.activate_laser_status_label = ctk.CTkLabel(section_frame_set_laser_current, text="●", text_color="#013220", font=("Arial", 16))
        self.activate_laser_status_label.grid(row=4, column=0, padx=(120,10), pady=5, sticky="w")

        section_frame_laser_commands = ctk.CTkFrame(self.laser_frame,fg_color="transparent")
        section_frame_laser_commands.grid(row=3, column=0, padx=10, pady=10, sticky="w")

        label_lc = ctk.CTkLabel(section_frame_laser_commands, text="Commands", font=("Segoe UI", 13, "bold"))
        label_lc.grid(row=0, column = 0, sticky="w", padx=10, pady=10)   

        self.laserEnableButton = ctk.CTkButton(section_frame_laser_commands, font=("Segoe UI", 13), text="Enable", width=100, command=self.enableLaser)
        self.laserEnableButton.grid(row=1, column=0, padx=10, pady=5, sticky="w")
        self.laser_enable_status_label = ctk.CTkLabel(section_frame_laser_commands, text="●", text_color="#013220", font=("Arial", 18))
        self.laser_enable_status_label.grid(row=1, column=0, padx=(120,0), pady=5)

        self.laserDisableButton = ctk.CTkButton(section_frame_laser_commands, font=("Segoe UI", 13), text="Disable", width=100, command=self.disableLaser)
        self.laserDisableButton.grid(row=1, column=1, padx=0, pady=5)
        self.laser_disable_status_label = ctk.CTkLabel(section_frame_laser_commands, text="●", text_color="#013220", font=("Arial", 18))
        self.laser_disable_status_label.grid(row=1, column=1, padx=(120,0), pady=5)

        self.laserStateButton = ctk.CTkButton(section_frame_laser_commands, font=("Segoe UI", 13), text="Laser State", width=100, command=self.laserState)
        self.laserStateButton.grid(row=2, column=0, padx=10, pady=15, sticky="w")
        self.laserStateLabel= ctk.CTkLabel(section_frame_laser_commands, text="●", text_color="#013220", font=("Arial", 18))
        self.laserStateLabel.grid(row=2, column=0, padx=(120,0), pady=15)

        self.ledStateButton = ctk.CTkButton(section_frame_laser_commands, font=("Segoe UI", 13), text="Led State", width=100, command=self.ledState)
        self.ledStateButton.grid(row=2, column=1, padx=0, pady=15)
        self.ledStateLabel= ctk.CTkLabel(section_frame_laser_commands, text="●", text_color="#013220", font=("Arial", 18))
        self.ledStateLabel.grid(row=2, column=1, padx=(120,0), pady=15)


    #the next two methods are only to update the label near to the slide bar
    def update_laser_current_display(self, value):
        rounded_value = round(float(value), 1)
        self.laser_current_var.set(rounded_value)
        self.laser_current_entry.delete(0, "end")
        self.laser_current_entry.insert(0, f"{rounded_value:.1f}")
        self.activate_laser_status_label.configure(text_color="#013220")

    def update_laser_current_slide(self, event=None):
        value = round(float(self.laser_current_entry.get()), 1)
        self.laser_current_var.set(value)

        if(15<value<50):
            self.laser_current_slider.set(value)

        self.laser_current_entry.delete(0, "end")
        self.laser_current_entry.insert(0, f"{value:.1f}")  # reformat entry
        self.activate_laser_status_label.configure(text_color="#013220")

    def update_led_current_display(self, value):
        self.led_current_value_label.configure(text=f"{value:.1f} mA")
        self.activate_laser_status_label.configure(text_color="#013220")   


    #this method update the currents LED and LASER
    def updateCurrentValue(self):
        laserCurrent = int(self.laser_current_var.get())
        #laserCurrent = round(self.laser_current_var.get(), 1) 

        time.sleep(0.5)
        ledCurrent = int(self.led_current_var.get())

        laserSucess = self.comms.set_laser_current(laserCurrent)
        ledSucess = self.comms.set_led_current(ledCurrent)

        if(laserSucess and ledSucess):
            self.activate_laser_status_label.configure(text_color="#00FF00")
        else:
            self.activate_laser_status_label.configure(text_color="#013220")


    #this method enable the laser
    def enableLaser(self):
        if(self.comms.enable_laser()):
            self.laser_enable_status_label.configure(text_color="#00FF00")
            self.laser_disable_status_label.configure(text_color="#013220")          


    def disableLaser(self):
        if(self.comms.disable_laser()):
            self.laser_enable_status_label.configure(text_color="#013220")
            self.laser_disable_status_label.configure(text_color="#00FF00")
      
    #activate the laser with the led current
    def ledState(self):
        if(self.comms.deactivate_laser()):
            self.ledStateLabel.configure(text_color="#00FF00")
            self.laserStateLabel.configure(text_color="#013220")

    #activate the laser with the laser cuurent
    def laserState(self):
        if(self.comms.activate_laser()):
            self.ledStateLabel.configure(text_color="#013220")
            self.laserStateLabel.configure(text_color="#00FF00")




    def create_sumitGDS_frame(self):
        title_label_motor= ctk.CTkLabel(self.motor_frame, text="Motor", font=("Arial", 15, "bold"))
        title_label_motor.grid(row=0, column=0, pady=10, sticky="nsew")
        self.motor_frame.grid_columnconfigure(0, weight=1)  # Allow column 0 to expand, center the label

    """
    *************************************************************************
                                  MOTOR SECTION
    *************************************************************************
    """
    def create_motor_frame(self):
        title_label_motor= ctk.CTkLabel(self.motor_frame, text="Motor", font=("Arial", 15, "bold"))
        title_label_motor.grid(row=0, column=0, pady=10, sticky="nsew")
        self.motor_frame.grid_columnconfigure(0, weight=1)  # Allow column 0 to expand, center the label

        #For the status
        section_frame_motorStatus = ctk.CTkFrame(self.motor_frame,fg_color="transparent")
        section_frame_motorStatus.grid(row=1, column=0, padx=10, pady=5, sticky="w")

        label_status = ctk.CTkLabel(section_frame_motorStatus, text="Status", font=("Segoe UI", 14, "bold"))
        label_status.grid(row=0, column = 0, sticky="w", padx=10, pady=5) 

        label_motorX = ctk.CTkLabel(section_frame_motorStatus, text="Motor X", font=("Segoe UI", 13, "bold"))
        label_motorX.grid(row=2, column = 0, sticky="nsew", padx=10, pady=5) 
        label_motorX.grid_columnconfigure(0, weight=1)

        label_motorY = ctk.CTkLabel(section_frame_motorStatus, text="Motor Y", font=("Segoe UI", 13, "bold"))
        label_motorY.grid(row=2, column = 2, sticky="nsew", padx=10, pady=5) 
        label_motorY.grid_columnconfigure(0, weight=1)

        label_motorZ = ctk.CTkLabel(section_frame_motorStatus, text="Motor Z", font=("Segoe UI", 13, "bold"))
        label_motorZ.grid(row=2, column = 3, sticky="nsew", padx=10, pady=5) 
        label_motorZ.grid_columnconfigure(0, weight=1)


        self.motorXfindIndexButton = ctk.CTkButton(section_frame_motorStatus, font=("Segoe UI", 13), text="Find Index", width=100, command=self.motorXFindIndex)
        self.motorXfindIndexButton.grid(row=3, column=0, padx=10, pady=5, sticky="w")

        self.motorXEncoderButton = ctk.CTkButton(section_frame_motorStatus, font=("Segoe UI", 13), text="Reset Encoder", width=100, command=self.motorXResetEncoder)
        self.motorXEncoderButton.grid(row=4, column=0, padx=10, pady=5, sticky="w")

        self.motorXRecoverButton = ctk.CTkButton(section_frame_motorStatus, font=("Segoe UI", 13), text="Recover", width=100, command=self.motorXRecover)
        self.motorXRecoverButton.grid(row=5, column=0, padx=10, pady=5, sticky="w")

        self.motorXfindIndexLabelT = ctk.CTkLabel(section_frame_motorStatus, text="Index found", font=("Arial", 13))
        self.motorXfindIndexLabelT.grid(row=3, column=0, padx=(85,0), pady=0)
        self.motorXfindIndexLabel = ctk.CTkLabel(section_frame_motorStatus, text="●", text_color="#013220", font=("Arial", 18))
        self.motorXfindIndexLabel.grid(row=3, column=0, padx=(220,0), pady=0)

        self.motorXPositionReachLabelT = ctk.CTkLabel(section_frame_motorStatus, text="Postion reached", font=("Arial", 13))
        self.motorXPositionReachLabelT.grid(row=4, column=0, padx=(110,0), pady=0)
        self.motorXPositionReachLabel = ctk.CTkLabel(section_frame_motorStatus, text="●", text_color="#013220", font=("Arial", 18))
        self.motorXPositionReachLabel.grid(row=4, column=0, padx=(220,0), pady=0)

        self.motorXEncoderErrorLabelT = ctk.CTkLabel(section_frame_motorStatus, text="Encoder error", font=("Arial", 13))
        self.motorXEncoderErrorLabelT.grid(row=5, column=0, padx=(95,0), pady=0)
        self.motorXEncoderErrorLabel = ctk.CTkLabel(section_frame_motorStatus, text="●", text_color="#330000", font=("Arial", 18))
        self.motorXEncoderErrorLabel.grid(row=5, column=0, padx=(220,0), pady=0)


        self.motorYfindIndexButton = ctk.CTkButton(section_frame_motorStatus, font=("Segoe UI", 13), text="Find Index", width=100, command=self.motorYFindIndex)
        self.motorYfindIndexButton.grid(row=3, column=2, padx=30, pady=5, sticky="w")

        self.motorYEncoderButton = ctk.CTkButton(section_frame_motorStatus, font=("Segoe UI", 13), text="Reset Encoder", width=100, command=self.motorYResetEncoder)
        self.motorYEncoderButton.grid(row=4, column=2, padx=30, pady=5, sticky="w")

        self.motorYRecoverButton = ctk.CTkButton(section_frame_motorStatus, font=("Segoe UI", 13), text="Recover", width=100, command=self.motorYRecover)
        self.motorYRecoverButton.grid(row=5, column=2, padx=30, pady=5, sticky="w")

        self.motorYfindIndexLabelT = ctk.CTkLabel(section_frame_motorStatus, text="Index found", font=("Arial", 13))
        self.motorYfindIndexLabelT.grid(row=3, column=2, padx=(105,0), pady=0)
        self.motorYfindIndexLabel = ctk.CTkLabel(section_frame_motorStatus, text="●", text_color="#013220", font=("Arial", 18))
        self.motorYfindIndexLabel.grid(row=3, column=2, padx=(240,0), pady=0)

        self.motorYPositionReachLabelT = ctk.CTkLabel(section_frame_motorStatus, text="Postion reached", font=("Arial", 13))
        self.motorYPositionReachLabelT.grid(row=4, column=2, padx=(130,0), pady=0)
        self.motorYPositionReachLabel = ctk.CTkLabel(section_frame_motorStatus, text="●", text_color="#013220", font=("Arial", 18))
        self.motorYPositionReachLabel.grid(row=4, column=2, padx=(240,0), pady=0)

        self.motorYEncoderErrorLabelT = ctk.CTkLabel(section_frame_motorStatus, text="Encoder error", font=("Arial", 13))
        self.motorYEncoderErrorLabelT.grid(row=5, column=2, padx=(115,0), pady=0)
        self.motorYEncoderErrorLabel = ctk.CTkLabel(section_frame_motorStatus, text="●", text_color="#330000", font=("Arial", 18))
        self.motorYEncoderErrorLabel.grid(row=5, column=2, padx=(240,0), pady=0)



        self.motorZfindIndexButton = ctk.CTkButton(section_frame_motorStatus, font=("Segoe UI", 13), text="Find Index", width=100, command=self.motorZFindIndex)
        self.motorZfindIndexButton.grid(row=3, column=3, padx=30, pady=5, sticky="w")

        self.motorZEncoderButton = ctk.CTkButton(section_frame_motorStatus, font=("Segoe UI", 13), text="Reset Encoder", width=100, command=self.motorZResetEncoder)
        self.motorZEncoderButton.grid(row=4, column=3, padx=30, pady=5, sticky="w")

        self.motorZRecoverButton = ctk.CTkButton(section_frame_motorStatus, font=("Segoe UI", 13), text="Recover", width=100, command=self.motorZRecover)
        self.motorZRecoverButton.grid(row=5, column=3, padx=30, pady=5, sticky="w")

        self.motorZfindIndexLabelT = ctk.CTkLabel(section_frame_motorStatus, text="Index found", font=("Arial", 13))
        self.motorZfindIndexLabelT.grid(row=3, column=3, padx=(105,0), pady=0)
        self.motorZfindIndexLabel = ctk.CTkLabel(section_frame_motorStatus, text="●", text_color="#013220", font=("Arial", 18))
        self.motorZfindIndexLabel.grid(row=3, column=3, padx=(240,0), pady=0)

        self.motorZPositionReachLabelT = ctk.CTkLabel(section_frame_motorStatus, text="Postion reached", font=("Arial", 13))
        self.motorZPositionReachLabelT.grid(row=4, column=3, padx=(130,0), pady=0)
        self.motorZPositionReachLabel = ctk.CTkLabel(section_frame_motorStatus, text="●", text_color="#013220", font=("Arial", 18))
        self.motorZPositionReachLabel.grid(row=4, column=3, padx=(240,0), pady=0)

        self.motorZEncoderErrorLabelT = ctk.CTkLabel(section_frame_motorStatus, text="Encoder error", font=("Arial", 13))
        self.motorZEncoderErrorLabelT.grid(row=5, column=3, padx=(115,0), pady=0)
        self.motorZEncoderErrorLabel = ctk.CTkLabel(section_frame_motorStatus, text="●", text_color="#330000", font=("Arial", 18))
        self.motorZEncoderErrorLabel.grid(row=5, column=3, padx=(240,0), pady=0)





        #For the Position
        section_frame_motorPosition = ctk.CTkFrame(self.motor_frame,fg_color="transparent")
        section_frame_motorPosition.grid(row=2, column=0, padx=10, pady=5, sticky="w")

        label_Position = ctk.CTkLabel(section_frame_motorPosition, text="Position", font=("Segoe UI", 14, "bold"))
        label_Position.grid(row=0, column = 0, sticky="w", padx=10, pady=15) 


        position_lbl = ctk.CTkLabel(section_frame_motorPosition, text="MotorX", font=("Segoe UI", 13, "bold"))
        position_lbl.grid(row=1, column=0, sticky="w", padx=10, pady=0)

        position_lbl1 = ctk.CTkLabel(section_frame_motorPosition, text="Position:", font=("Segoe UI", 13))
        position_lbl1.grid(row=2, column=0, sticky="w", padx=10, pady=(5))

        self.motorXPosition= ctk.CTkEntry(section_frame_motorPosition, font=("Segoe UI", 15), width=120)
        self.motorXPosition.grid(row=2, column=0, padx=(70,0))
        self.motorXPositionUnits = ctk.CTkComboBox(section_frame_motorPosition, values=["mm", "µm", "nm"], width=80, state="readonly")
        self.motorXPositionUnits.set("mm")
        self.motorXPositionUnits.grid(row=2, column=1, padx=10, sticky="w")
        speed_lbl = ctk.CTkLabel(section_frame_motorPosition, text="Speed:", font=("Segoe UI", 13))
        speed_lbl.grid(row=3, column=0, sticky="w", padx=10, pady=5)
        self.motorXSpeed = ctk.CTkEntry(section_frame_motorPosition, width=120)
        self.motorXSpeed.grid(row=3, column=0, padx=(70,0))
        self.motorXSpeedUnits = ctk.CTkComboBox(section_frame_motorPosition, values=["mm/s", "µm/s", "nm/s"], width=80, state="readonly")
        self.motorXSpeedUnits.set("mm/s")
        self.motorXSpeedUnits.grid(row=3, column=1, padx=10, sticky="w")
        home_btn = ctk.CTkButton(section_frame_motorPosition, text="Home", width=100, command=self.motorXHome)
        home_btn.grid(row=2, column=1, padx=110, pady=10)
        go_btn = ctk.CTkButton(section_frame_motorPosition, text="GO!", hover_color="#1E90FF", width=100, command=self.motorXGoButton)
        go_btn.grid(row=3, column=1, padx=110, pady=10)
        position_lbl2 = ctk.CTkLabel(section_frame_motorPosition, text="MotorY", font=("Segoe UI", 13, "bold"))
        position_lbl2.grid(row=4, column=0, sticky="w", padx=10, pady=(25,0))
        position_lbl3 = ctk.CTkLabel(section_frame_motorPosition, text="Position:", font=("Segoe UI", 13))
        position_lbl3.grid(row=5, column=0, sticky="w", padx=10, pady=(5))

        self.motorYPosition= ctk.CTkEntry(section_frame_motorPosition, font=("Segoe UI", 15), width=120)
        self.motorYPosition.grid(row=5, column=0, padx=(70,0))
        self.motorYPositionUnits = ctk.CTkComboBox(section_frame_motorPosition, values=["mm", "µm", "nm"], width=80, state="readonly")
        self.motorYPositionUnits.set("mm")
        self.motorYPositionUnits.grid(row=5, column=1, padx=10, sticky="w")
        speed_lbl1 = ctk.CTkLabel(section_frame_motorPosition, text="Speed:", font=("Segoe UI", 13))
        speed_lbl1.grid(row=6, column=0, sticky="w", padx=10, pady=5)
        self.motorYSpeed = ctk.CTkEntry(section_frame_motorPosition, width=120)
        self.motorYSpeed.grid(row=6, column=0, padx=(70,0))
        self.motorYSpeedUnits = ctk.CTkComboBox(section_frame_motorPosition, values=["mm/s", "µm/s", "nm/s"], width=80, state="readonly")
        self.motorYSpeedUnits.set("mm/s")
        self.motorYSpeedUnits.grid(row=6, column=1, padx=10, sticky="w")
        home_btn1 = ctk.CTkButton(section_frame_motorPosition, text="Home", width=100, command=self.motorYHome)
        home_btn1.grid(row=5, column=1, padx=110, pady=10)
        go_btn1 = ctk.CTkButton(section_frame_motorPosition, text="GO!", hover_color="#1E90FF", width=100, command=self.motorYGoButton)
        go_btn1.grid(row=6, column=1, padx=110, pady=10)

        position_lbl1 = ctk.CTkLabel(section_frame_motorPosition, text="MotorZ", font=("Segoe UI", 13, "bold"))
        position_lbl1.grid(row=8, column=0, sticky="w", padx=10, pady=0)
        position_lbl3 = ctk.CTkLabel(section_frame_motorPosition, text="Position:", font=("Segoe UI", 13))
        position_lbl3.grid(row=9, column=0, sticky="w", padx=10, pady=(5))
        self.motorZPosition= ctk.CTkEntry(section_frame_motorPosition, font=("Segoe UI", 15), width=120)
        self.motorZPosition.grid(row=9, column=0, padx=(70,0))
        self.motorZPositionUnits = ctk.CTkComboBox(section_frame_motorPosition, values=["mm", "µm", "nm"], width=80, state="readonly")
        self.motorZPositionUnits.set("mm")
        self.motorZPositionUnits.grid(row=9, column=1, padx=10, sticky="w")
        speed_lbl1 = ctk.CTkLabel(section_frame_motorPosition, text="Speed:", font=("Segoe UI", 13))
        speed_lbl1.grid(row=10, column=0, sticky="w", padx=10, pady=5)
        self.motorZSpeed = ctk.CTkEntry(section_frame_motorPosition, width=120)
        self.motorZSpeed.grid(row=10, column=0, padx=(70,0))
        self.motorZSpeedUnits = ctk.CTkComboBox(section_frame_motorPosition, values=["mm/s", "µm/s", "nm/s"], width=80, state="readonly")
        self.motorZSpeedUnits.set("mm/s")
        self.motorZSpeedUnits.grid(row=10, column=1, padx=10, sticky="w")
        home_btn2 = ctk.CTkButton(section_frame_motorPosition, text="Home", width=100, command=self.motorZHome)
        home_btn2.grid(row=10, column=1, padx=110, pady=10)
        go_btn2 = ctk.CTkButton(section_frame_motorPosition, text="GO!", hover_color="#1E90FF", width=100, command=self.motorZGoButton)
        go_btn2.grid(row=9, column=1, padx=110, pady=10)




    def motorXHome(self):
        self.comms.motorXToHome()
    
    def motorYHome(self):
        self.comms.motorYToHome()

    def motorZHome(self):
        self.comms.motorZToHome()



    def motorXGoButton(self):
        # Get values from GUI
        position = self.motorXPosition.get()
        pos_units = self.motorXPositionUnits.get()
        speed = self.motorXSpeed.get()
        speed_units = self.motorXSpeedUnits.get()

        sucess = self.comms.set_motion_parameters_motorX(position, pos_units, speed)
        if sucess:
            self.motorXPositionReachLabel.configure(text_color="#00FF00")   

    def motorYGoButton(self):
        # Get values from GUI
        position = self.motorYPosition.get()
        pos_units = self.motorYPositionUnits.get()
        speed = self.motorYSpeed.get()
        speed_units = self.motorYSpeedUnits.get()

        sucess = self.comms.set_motion_parameters_motorY(position, pos_units, speed)
        if sucess:
            self.motorYPositionReachLabel.configure(text_color="#00FF00")   

    def motorZGoButton(self):
        # Get values from GUI
        position = float(self.motorZPosition.get())
        
        if(position<0):
            position = 0
            self.motorZPosition.delete(0, "end")
            self.motorZPosition.insert(0, str(position))
        
        if(position>5):
            position = 5
            self.motorZPosition.delete(0, "end")
            self.motorZPosition.insert(0, str(position))

        pos_units = self.motorZPositionUnits.get()
        speed = self.motorZSpeed.get()
        speed_units = self.motorZSpeedUnits.get()

        sucess = self.comms.set_motion_parameters_motorZ(position, pos_units, speed)
        if sucess:
            self.motorZPositionReachLabel.configure(text_color="#00FF00")   



    def motorXFindIndex(self):
        if(self.comms.motorXfindIndex()):
            self.motorXfindIndexLabel.configure(text_color="#00FF00")
        else:
            self.motorXfindIndexLabel.configure(text_color="#013220")

    def motorXResetEncoder(self):
        if(self.comms.motorXResetEncoder()):
            self.motorXEncoderErrorLabel.configure(text_color="#330000")
        else:
            self.motorXEncoderErrorLabel.configure(text_color="#FF0000")           
    
    def motorXRecover(self):
        self.comms.motorXRecover()
        self.motorXEncoderErrorLabel.configure(text_color="#330000")
        self.motorXfindIndexLabel.configure(text_color="##013220")
        self.motorXPositionReachLabel.configure(text_color="##013220")


    def motorYFindIndex(self):
        if(self.comms.motorYfindIndex()):
            self.motorYfindIndexLabel.configure(text_color="#00FF00")
        else:
            self.motorYfindIndexLabel.configure(text_color="##013220")

    def motorYResetEncoder(self):
        if(self.comms.motorYResetEncoder()):
            self.motorXEncoderErrorLabel.configure(text_color="#330000")
        else:
            self.motorXEncoderErrorLabel.configure(text_color="#FF0000")           
    
    def motorYRecover(self):
        self.comms.motorYRecover()
        self.motorXEncoderErrorLabel.configure(text_color="#330000")
        self.motorXfindIndexLabel.configure(text_color="##013220")
        self.motorXPositionReachLabel.configure(text_color="##013220")



    def motorZFindIndex(self):
        if(self.comms.motorZfindIndex()):
            self.motorZfindIndexLabel.configure(text_color="#00FF00")
        else:
            self.motorZfindIndexLabel.configure(text_color="##013220")

    def motorZResetEncoder(self):
        if(self.comms.motorZResetEncoder()):
            self.motorZEncoderErrorLabel.configure(text_color="#330000")
        else:
            self.motorZEncoderErrorLabel.configure(text_color="#FF0000")           
    
    def motorZRecover(self):
        self.comms.motorZRecover()
        self.motorZEncoderErrorLabel.configure(text_color="#330000")
        self.motorZfindIndexLabel.configure(text_color="##013220")
        self.motorZPositionReachLabel.configure(text_color="##013220")




    """
    *************************************************************************
                                  MESSAGE SECTION
    *************************************************************************
    """
    def create_message_frame(self):

        self.log_text = ctk.CTkTextbox(self.message_frame, width=400, height=100, state="disabled", font=("Arial", 12), wrap="word")
        self.log_text.pack(side=ctk.LEFT, padx=5, pady=5)

        #log_scrollbar = ctk.CTkScrollbar(self.message_frame, command=self.log_text.yview)
        #log_scrollbar.pack(side=ctk.RIGHT, padx=2, pady=5)

        #self.log_text.configure(yscrollcommand=log_scrollbar.set)

    def log_message(self, message):
        print(message)  # Keep terminal output
        self.log_text.configure(state="normal")  # Enable editing
        self.log_text.insert("end", message + "\n")  # Append message
        self.log_text.configure(state="disabled")  # Disable editing
        self.log_text.see("end")  # Auto-scroll to latest message


    """
    *************************************************************************
                                END
    *************************************************************************
    """




if __name__ == "__main__":
    root = ctk.CTk()
    app = DLWApp(root)
    root.mainloop()


