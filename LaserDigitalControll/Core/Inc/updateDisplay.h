/*
 * updateDisplay.h
 *
 *  Created on: Nov 4, 2024
 *      Author: andre
 */

#ifndef INC_UPDATEDISPLAY_H_
#define INC_UPDATEDISPLAY_H_

#include "stm32f1xx_hal.h"
#include "main.h"
#include "adc.h"
#include "MCP4725.h"
#include "LCD.h"
#include <string.h>

#define HOME_STATE 1
#define ERRO_STATE 2
#define UPDATEDISPLAY_STATE 3
#define RESTAUREDISPLAY_STATE 4

void updateDisplay(char* oldCurrent, char* oldTemperature, uint8_t* alarm, int* state);
void currentToString(float value, char*buffer);
void temperatureToString(float value, char*buffer);
float getTemperature(void);
float getCurrent(void);


#endif /* INC_UPDATEDISPLAY_H_ */
