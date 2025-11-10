
#include "MCP4725.h"

MCP4725 myMCP4725;



MCP4725 MCP4725_Init(I2C_HandleTypeDef* hi2c, MCP4725Ax_ADDRESS addr, MCP4725_COMMAND_TYPE comand)
{
	MCP4725 _MCP4725;

	_MCP4725._i2cAddress = (uint16_t)(addr<<1);
	_MCP4725.hi2c = hi2c;
	_MCP4725._comand =comand;

	return _MCP4725;
}


uint16_t MCP4725_SetVoltage(float voltage, MCP4725* _MCP4725)
{
    uint16_t val;

    if (voltage >= 0 && voltage <= MCP4725_MAX_VOLTAGE) {
        val = voltage * 4096 / MCP4725_MAX_VOLTAGE;
    } else {
        return MCP4725_ERROR;
    }

    uint8_t data[3];
    data[0] = _MCP4725->_comand; // Use the command type from the struct
    data[1] = (val >> 4);        // Upper 8 bits of the 12-bit DAC value
    data[2] = (val << 4);        // Lower 4 bits shifted left

    // No double shifting for the address
    HAL_StatusTypeDef result = HAL_I2C_Master_Transmit(_MCP4725->hi2c, _MCP4725->_i2cAddress, data, 3, HAL_MAX_DELAY);

    if (result != HAL_OK) {
        return MCP4725_ERROR;
    }
    return MCP4725_SUCESS;
}



uint16_t MCP4725_Reset(void)
{
	uint8_t buffer[1] = {MCP4725_GENERAL_CALL_RESET};
	HAL_StatusTypeDef result = HAL_I2C_Master_Transmit(&hi2c1, MCP4725_GENERAL_CALL_ADDRESS, buffer, 1, HAL_MAX_DELAY);
    if (result != HAL_OK){
    	return MCP4725_ERROR;
    }

    HAL_Delay(1);  // Short delay to allow the MCP4725 to process the command
    return MCP4725_SUCESS;
}

uint8_t MCP4725_IsConnected(MCP4725* _MCP4725)
{
	return HAL_I2C_IsDeviceReady(_MCP4725->hi2c, _MCP4725->_i2cAddress, 2, 100) == HAL_OK;
}

