#ifndef INC_LCD_CONFIG_H_
#define INC_LCD_CONFIG_H_
#include "main.h"




//4 pin mode -> pins
#define DATA4_Pin LCD_D4_Pin
#define DATA5_Pin LCD_D5_Pin
#define DATA6_Pin LCD_D6_Pin
#define DATA7_Pin LCD_D7_Pin

#define RS_Pin LCD_RS_Pin
#define E_Pin  LCD_E_Pin
//RW Pin not used,connect to GND


// ports
#define GPIO_PORT_DATA_4 LCD_D4_GPIO_Port
#define GPIO_PORT_DATA_5 LCD_D5_GPIO_Port
#define GPIO_PORT_DATA_6 LCD_D6_GPIO_Port
#define GPIO_PORT_DATA_7 LCD_D7_GPIO_Port

#define GPIO_PORT_RS LCD_RS_GPIO_Port
#define GPIO_PORT_E  LCD_E_GPIO_Port




#endif /* INC_LCD_CONFIG_H_ */
