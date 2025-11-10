/*
 * updateDisplay.c
 *
 *  Created on: Nov 4, 2024
 *      Author: andre
 */

#include "updateDisplay.h"


float getCurrent(void){
	float voltage, current;
	uint16_t adcValue;

	ADC_Select_CH3();
	HAL_ADC_Start(&hadc1);
	HAL_ADC_PollForConversion(&hadc1, 1000);
	adcValue = HAL_ADC_GetValue(&hadc1);
	HAL_ADC_Stop(&hadc1);

    voltage = (adcValue / ADC_RESOLUTION) * ADC_MAX_VOLTAGE;
    current = (voltage / IMON_GAIN) * 1000; // 0 - 250mV  -> 0-250mA

    return current;
}


float getTemperature(void){
	float STMVoltage, Vo, R, temperature;
	uint16_t Ro = 10000;
	uint16_t adcValue;
	float A = 0.00190537;
	float B = 0.000392198;
	float C = -2.91116346e-6;

	ADC_Select_CH2();
	HAL_ADC_Start(&hadc1);
	HAL_ADC_PollForConversion(&hadc1, 1000);
	adcValue = HAL_ADC_GetValue(&hadc1);
	HAL_ADC_Stop(&hadc1);

	STMVoltage = (adcValue / ADC_RESOLUTION) * ADC_MAX_VOLTAGE;
	Vo = STMVoltage/2;
	if(Vo<=0) return 0;

	R = Ro * (1.79-Vo)/Vo;
	temperature = ( 1/( A + B*log(R) + C*pow(log(R),3) ) )-273;

    return temperature;
}


void temperatureToString(float value, char*buffer){
	int integerPart = (int) value;
	int decimalPart = (int) ((value-integerPart)*10);

	if( (integerPart/10) <= 0){
		strcpy(buffer, "Temp:  .  C    ");
		buffer[6] = ((char)(integerPart%10)+'0');
		buffer[8] = ((char)(decimalPart%10)+'0');
	}
	else{
		strcpy(buffer, "Temp:   .  C   ");
		buffer[7] = ((char)(integerPart%10)+'0');
		integerPart = integerPart/10;
		buffer[6] = ((char)(integerPart%10)+'0');
		buffer[9] = ((char)(decimalPart%10)+'0');
	}
}


void currentToString(float value, char*buffer){
	int integerPart = (int) value;
	int decimalPart = (int) (value-integerPart)*10;

	if( (integerPart/10) <= 0){ //only 1 integer
		strncpy(buffer, "I:  .  mA      ", LCD_LENGHT);
		buffer[3] = ((char)(integerPart%10)+'0');
		buffer[5] = ((char)(decimalPart%10)+'0');
	}

	if( (integerPart/100) <= 0){ //2 integer
		strncpy(buffer, "I:   .  mA     ", LCD_LENGHT);
		buffer[4] = ((char)(integerPart%10)+'0');
		integerPart = integerPart/10;
		buffer[3] = ((char)(integerPart%10)+'0');
		buffer[6] = ((char)(decimalPart%10)+'0');
	}

	else{
		strncpy(buffer, "I:    .  mA    ", LCD_LENGHT);
		buffer[5] = ((char)(integerPart%10)+'0'); //234
		integerPart = integerPart/10; //23
		buffer[4] = ((char)(integerPart%10)+'0');
		integerPart = integerPart/10; //2
		buffer[3] = ((char)(integerPart%10)+'0');
		buffer[7] = ((char)(decimalPart%10)+'0');
	}
}



void updateDisplay(char* oldCurrent, char* oldTemperature, uint8_t* alarmFlag, int* state){

}



