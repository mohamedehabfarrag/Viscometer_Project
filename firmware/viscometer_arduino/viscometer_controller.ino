#include <OneWire.h>
#include <DallasTemperature.h>

// ================= PIN CONFIGURATION =================

#define TEMP_PIN 4

#define ENCODER_PIN 2

#define MOTOR_ENA 5
#define MOTOR_IN1 8
#define MOTOR_IN2 9

// ================= MOTOR CONFIGURATION =================

// Temporary value for software development.
// Must be verified using the actual motor datasheet.

#define ENCODER_PULSES_PER_REV 374

#define MAX_RPM 130.0

// ================= TEMPERATURE SENSOR =================

OneWire oneWire(TEMP_PIN);

DallasTemperature temperatureSensor(&oneWire);

float temperatureC = 0.0;

unsigned long lastTemperatureRequest = 0;

bool temperatureConversionPending = false;

// ================= ENCODER VARIABLES =================

volatile unsigned long encoderPulses = 0;

float actualRPM = 0.0;

unsigned long lastRPMUpdate = 0;

const unsigned long RPM_INTERVAL = 500;

// ================= MOTOR CONTROL =================

float targetRPM = 0.0;

float integralError = 0.0;

float motorPWM = 0.0;

const float KP = 1.5;
const float KI = 0.8;

unsigned long lastControlUpdate = 0;

const unsigned long CONTROL_INTERVAL = 100;

// ================= SERIAL COMMUNICATION =================

String serialBuffer = "";

unsigned long lastSerialSend = 0;

const unsigned long SERIAL_INTERVAL = 200;


// ================= ENCODER INTERRUPT =================

void encoderISR()
{
    encoderPulses++;
}


// ================= READ SERIAL COMMAND =================

void readSerialCommand()
{
    while (Serial.available())
    {
        char incomingChar = Serial.read();

        if (incomingChar == '\n')
        {
            serialBuffer.trim();

            if (serialBuffer.startsWith("SPEED:"))
            {
                float receivedRPM =
                    serialBuffer.substring(6).toFloat();

                targetRPM = constrain(
                    receivedRPM,
                    0.0,
                    MAX_RPM
                );

                if (targetRPM == 0.0)
                {
                    integralError = 0.0;
                    motorPWM = 0.0;
                }
            }

            serialBuffer = "";
        }
        else
        {
            if (serialBuffer.length() < 40)
            {
                serialBuffer += incomingChar;
            }
        }
    }
}


// ================= TEMPERATURE UPDATE =================

void updateTemperature()
{
    unsigned long currentTime = millis();

    if (!temperatureConversionPending)
    {
        if (currentTime - lastTemperatureRequest >= 1000)
        {
            temperatureSensor.requestTemperatures();

            lastTemperatureRequest = currentTime;

            temperatureConversionPending = true;
        }
    }
    else
    {
        if (currentTime - lastTemperatureRequest >= 750)
        {
            float newTemperature =
                temperatureSensor.getTempCByIndex(0);

            if (
                newTemperature != DEVICE_DISCONNECTED_C &&
                newTemperature >= -55.0 &&
                newTemperature <= 125.0
            )
            {
                temperatureC = newTemperature;
            }

            temperatureConversionPending = false;
        }
    }
}


// ================= RPM CALCULATION =================

void updateRPM()
{
    unsigned long currentTime = millis();

    if (currentTime - lastRPMUpdate >= RPM_INTERVAL)
    {
        noInterrupts();

        unsigned long pulses = encoderPulses;

        encoderPulses = 0;

        interrupts();

        unsigned long elapsedTime =
            currentTime - lastRPMUpdate;

        actualRPM =
            (pulses * 60000.0) /
            (ENCODER_PULSES_PER_REV * elapsedTime);

        lastRPMUpdate = currentTime;
    }
}


// ================= MOTOR CONTROL =================

void controlMotor()
{
    unsigned long currentTime = millis();

    if (currentTime - lastControlUpdate >= CONTROL_INTERVAL)
    {
        float dt =
            (currentTime - lastControlUpdate) / 1000.0;

        lastControlUpdate = currentTime;

        if (targetRPM <= 0.0)
        {
            motorPWM = 0.0;
            integralError = 0.0;
        }
        else
        {
            float error = targetRPM - actualRPM;

            integralError += KI * error * dt;

            integralError = constrain(
                integralError,
                -255.0,
                255.0
            );

            motorPWM =
                KP * error + integralError;

            motorPWM = constrain(
                motorPWM,
                0.0,
                255.0
            );
        }

        digitalWrite(MOTOR_IN1, HIGH);
        digitalWrite(MOTOR_IN2, LOW);

        analogWrite(
            MOTOR_ENA,
            (int)motorPWM
        );
    }
}


// ================= SEND SENSOR DATA =================

void sendSensorData()
{
    unsigned long currentTime = millis();

    if (currentTime - lastSerialSend >= SERIAL_INTERVAL)
    {
        Serial.print("TEMP:");
        Serial.print(temperatureC, 2);

        Serial.print(",RPM:");
        Serial.println(actualRPM, 2);

        lastSerialSend = currentTime;
    }
}


// ================= SETUP =================

void setup()
{
    Serial.begin(115200);

    pinMode(ENCODER_PIN, INPUT_PULLUP);

    pinMode(MOTOR_ENA, OUTPUT);
    pinMode(MOTOR_IN1, OUTPUT);
    pinMode(MOTOR_IN2, OUTPUT);

    digitalWrite(MOTOR_IN1, LOW);
    digitalWrite(MOTOR_IN2, LOW);

    analogWrite(MOTOR_ENA, 0);

    attachInterrupt(
        digitalPinToInterrupt(ENCODER_PIN),
        encoderISR,
        RISING
    );

    temperatureSensor.begin();

    temperatureSensor.setWaitForConversion(false);

    lastRPMUpdate = millis();
    lastControlUpdate = millis();

    Serial.println("Viscometer Controller Started");
}


// ================= MAIN LOOP =================

void loop()
{
    readSerialCommand();

    updateTemperature();

    updateRPM();

    controlMotor();

    sendSensorData();
}