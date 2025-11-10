#include "uart.h"

extern MCP4725 myMCP4725;


CommandType ParseCommand(const char *command)
{
	//HAL_Delay(1000);
    if (strstr(command, "turn on laser") != NULL)  return CMD_TURN_ON_LASER;
    if (strstr(command, "turn off laser") != NULL) return CMD_TURN_OFF_LASER;
    if (strstr(command, "enable laser") != NULL)   return CMD_ENABLE_LASER;
	if (strstr(command, "disable laser") != NULL)  return CMD_DISABLE_LASER;

    return CMD_UNKNOWN;
}



void USB_ReceiveCMD(uint8_t* data, uint32_t *Len)
{
	char str_on[] = {"laser activated with success\n"};
	char str_off[] = {"laser deactivated with success\n"};
	char str_Elaser[] = {"laser is enable\n"};
	char str_DElaser[] = {"laser is disable\n"};

    uint8_t buffer[64];
    uint8_t len = (uint8_t)(*Len);
    memcpy( buffer, data, len);

	CommandType cmd = ParseCommand((char *)buffer);

	switch (cmd)
	{
		case CMD_TURN_ON_LASER:
			MCP4725_SetVoltage(TURN_ON_LASER_VOLTAGE, &myMCP4725);
			CDC_Transmit_FS((uint8_t*)str_on, strlen(str_on));
		break;

		case CMD_TURN_OFF_LASER:
			MCP4725_SetVoltage(TURN_OFF_LASER_VOLTAGE, &myMCP4725);
			CDC_Transmit_FS((uint8_t*)str_off, strlen(str_off));
		break;

		case CMD_ENABLE_LASER: //to enable the laser needs to shot J4-1 and J4-2. J4-2 is connected to ground by default. So to activate the laser J4-1 should be connected to ground
			HAL_GPIO_WritePin(RemoteEnableInput_GPIO_Port, RemoteEnableInput_Pin, GPIO_PIN_SET);
			CDC_Transmit_FS((uint8_t*)str_Elaser, strlen(str_Elaser));
		break;

		case CMD_DISABLE_LASER:
			HAL_GPIO_WritePin(RemoteEnableInput_GPIO_Port, RemoteEnableInput_Pin, GPIO_PIN_RESET);
			CDC_Transmit_FS((uint8_t*)str_DElaser, strlen(str_DElaser));
		break;

		case CMD_UNKNOWN:
			break;

		default:
			break;
	}

	memset(buffer, '\0', 64); //clean the buffer

}

