
#ifndef MCP4725_h
#define MCP4725_h

#include "main.h"
#include <math.h>
#include "i2c.h"

#define MCP4725_MAX_VOLTAGE 3.3

#define MCP4725_ERROR 0
#define MCP4725_SUCESS 1

#define MCP4725_GENERAL_CALL_RESET   0x06
#define MCP4725_GENERAL_CALL_ADDRESS 0x00



typedef enum
{
  MCP4725A0_ADDR_A00         = 0x60,                              //i2c address, A0 = 0
  MCP4725A0_ADDR_A01         = 0x61,                              //i2c address, A0 = 1

  MCP4725A1_ADDR_A00         = 0x62,                              //i2c address, A0 = 0
  MCP4725A1_ADDR_A01         = 0x63,                              //i2c address, A0 = 1

  MCP4725A2_ADDR_A00         = 0x64,                              //i2c address, A0 = 0
  MCP4725A2_ADDR_A01         = 0x65                               //i2c address, A0 = 1
}
MCP4725Ax_ADDRESS;

typedef enum
{
  MCP4725_FAST_MODE          = 0x00,                              //writes data to DAC register
  MCP4725_REGISTER_MODE      = 0x40,                              //writes data & configuration bits to DAC register
  MCP4725_EEPROM_MODE        = 0x60                               //writes data & configuration bits to DAC register & EEPROM
}
MCP4725_COMMAND_TYPE;


typedef struct MCP
{
	// Privates:
	I2C_HandleTypeDef* hi2c;
	MCP4725Ax_ADDRESS _i2cAddress;
	MCP4725_COMMAND_TYPE _comand;
} MCP4725;


extern MCP4725 myMCP4725;


MCP4725 MCP4725_Init(I2C_HandleTypeDef* hi2c, MCP4725Ax_ADDRESS addr, MCP4725_COMMAND_TYPE comand);
uint16_t MCP4725_SetVoltage(float voltage, MCP4725* _MCP4725);
uint16_t MCP4725_Reset(void);
uint8_t MCP4725_IsConnected(MCP4725* _MCP4725);

#endif
