#ifndef UART_H
#define UART_H

#include "stm32f1xx_hal.h"
#include "MCP4725.h"
#include "main.h"
#include "usbd_cdc_if.h"
#include <string.h>


typedef enum {
    CMD_UNKNOWN,
    CMD_TURN_ON_LASER,
    CMD_TURN_OFF_LASER,
	CMD_ENABLE_LASER,
	CMD_DISABLE_LASER
} CommandType;


void USB_ReceiveCMD(uint8_t* data, uint32_t *Len);


#endif
