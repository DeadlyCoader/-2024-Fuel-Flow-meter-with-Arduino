volatile int flow_frequency; 
float vol = 0.0, l_minute;
unsigned char flowsensor = 2; 
unsigned long currentTime;
unsigned long cloopTime;
float targetVol = 0.5;
float volCheck = -1.0;
#include <LiquidCrystal_I2C.h>

int gL = 8;  
int rL = 9;   
int buzzer = 6;

LiquidCrystal_I2C lcd(0x27, 16, 2);  

bool targetReached = false;
bool gLState = false;
unsigned long previousTimeBlink = 0;
unsigned long blinkInterval = 500;  

void flow() {
  flow_frequency++;
}

void setup() {
  pinMode(gL, OUTPUT);
  pinMode(rL, OUTPUT);
  pinMode(buzzer, OUTPUT);

  lcd.init();                      
  lcd.backlight();
  pinMode(flowsensor, INPUT);
  digitalWrite(flowsensor, HIGH); 
  Serial.begin(9600);

  lcd.begin(16, 2);
  attachInterrupt(digitalPinToInterrupt(flowsensor), flow, RISING); 

  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("FUEL FLOW METER");
  lcd.setCursor(0, 1);

  currentTime = millis();
  cloopTime = currentTime;
}

void loop() {
  
  if (Serial.available() > 0) {
    float newTargetVol = Serial.parseFloat(); 

    if(newTargetVol != 0.0) {
      targetVol = newTargetVol;
      targetReached = false;
      Serial.print("Target Volume set to: ");
      Serial.println(newTargetVol);
      lcd.clear();
      lcd.setCursor(0, 0);
      lcd.print("Target: ");
      lcd.print(targetVol);
      lcd.print(" L    ");
      digitalWrite(gL, LOW); 
      vol = 0.0; 
    } else {
      Serial.print("Invalid Input");
    }

    digitalWrite(buzzer, LOW);
    digitalWrite(rL, LOW);
  }

  currentTime = millis();

  if (currentTime >= (cloopTime + 1000)) {
    cloopTime = currentTime; 

    if (flow_frequency != 0) {
      l_minute = (flow_frequency / 7.5); 

      if (vol < targetVol) {
        volCheck = vol;
        
        
        if (currentTime - previousTimeBlink >= blinkInterval) {
          previousTimeBlink = currentTime;
          gLState = !gLState;
          digitalWrite(gL, gLState); 
        }

      } else {
        
        if (!targetReached) {  
          targetReached = true; 
          digitalWrite(gL, HIGH);
          Serial.println("Target volume has BEEN reached!!");
          lcd.setCursor(0, 0);
          lcd.print("Target Reached");
        }
      }

      digitalWrite(rL, LOW);
      digitalWrite(buzzer, LOW);


      lcd.setCursor(0, 0);
      lcd.print("Target: ");
      lcd.print(targetVol);
      lcd.print(" L    ");
      //lcd.print("     ");

      l_minute = l_minute / 60;
      lcd.setCursor(0, 1);
      vol += l_minute; 
      lcd.print("Vol: ");
      lcd.print(vol);
      lcd.print(" L    ");

      flow_frequency = 0; 

      Serial.print(l_minute, DEC);
      Serial.print(" L/Sec, Volume: ");
      Serial.println(vol);
    } 
    else {
      
      if (vol < targetVol && !targetReached) {
        digitalWrite(gL, LOW); 

        digitalWrite(rL, HIGH);
        digitalWrite(buzzer, HIGH); 
      }

      Serial.println("Flow rate: 0");
      lcd.setCursor(0, 0);
      lcd.print("Target: ");
      lcd.print(targetVol);
      lcd.print("L     ");

      lcd.setCursor(0, 1);
      lcd.print("Vol: ");
      lcd.print(vol);
      lcd.print(" L      ");
    }
  }
}