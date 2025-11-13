#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>

// --- CONFIGURAÇÕES ---
const char* ssid = "SUA_REDE_WIFI";         // TROQUE PELA SUA REDE WIFI
const char* password = "SUA_SENHA_WIFI";     // TROQUE PELA SUA SENHA
const char* serverUrl = "http://IP_DO_RASPBERRY_PI:5000/api/data"; // TROQUE PELO IP DO RASPBERRY PI

// --- PINOS ---
const int soilMoisturePin = 34; // Pino analógico do sensor de umidade
const int pumpPin = 26;         // Pino digital do relé da bomba

// --- VARIÁVEIS GLOBAIS ---
unsigned long previousMillis = 0;
const long interval = 600000; // Intervalo de envio de dados (10 minutos em ms)

void setup() {
  Serial.begin(115200);
  pinMode(pumpPin, OUTPUT);
  digitalWrite(pumpPin, HIGH); // Relés geralmente são ativados com LOW, então HIGH desliga

  connectToWiFi();
}

void loop() {
  unsigned long currentMillis = millis();

  if (currentMillis - previousMillis >= interval) {
    previousMillis = currentMillis;
    
    // 1. Ler umidade do solo
    int rawValue = analogRead(soilMoisturePin);
    // Mapear o valor bruto (0-4095) para uma porcentagem (0-100%)
    // ATENÇÃO: A faixa do seu sensor pode variar! Calibre isso.
    // Ex: 3000 (seco) a 1500 (molhado)
    int moisturePercentage = map(rawValue, 3000, 1500, 0, 100);
    moisturePercentage = constrain(moisturePercentage, 0, 100);

    Serial.printf("Umidade do solo: %d%%\n", moisturePercentage);

    // 2. Enviar dados para o servidor
    if (WiFi.status() == WL_CONNECTED) {
      HTTPClient http;
      http.begin(serverUrl);
      http.addHeader("Content-Type", "application/json");

      // Criar o payload JSON
      DynamicJsonDocument doc(256);
      doc["crop_id"] = 1; // ID da cultura ativa no momento
      doc["moisture"] = moisturePercentage;
      
      String jsonString;
      serializeJson(doc, jsonString);

      int httpResponseCode = http.POST(jsonString);
      
      if (httpResponseCode > 0) {
        String response = http.getString();
        Serial.println(httpResponseCode);
        Serial.println(response);

        // 3. Processar a resposta do servidor
        DynamicJsonDocument responseDoc(256);
        deserializeJson(responseDoc, response);
        
        if (responseDoc["irrigate"] == true) {
          int duration = responseDoc["duration"];
          Serial.printf("Comando recebido: Irrigar por %d segundos.\n", duration);
          irrigate(duration);
        } else {
          Serial.println("Comando recebido: Não irrigar.");
        }
      } else {
        Serial.print("Erro no envio HTTP: ");
        Serial.println(httpResponseCode);
      }
      http.end();
    } else {
      Serial.println("WiFi Desconectado. Tentando reconectar...");
      connectToWiFi();
    }
  }
}

void irrigate(int seconds) {
  Serial.println("Ligando a bomba...");
  digitalWrite(pumpPin, LOW); // Liga a bomba
  delay(seconds * 1000);
  digitalWrite(pumpPin, HIGH); // Desliga a bomba
  Serial.println("Bomba desligada.");
}

void connectToWiFi() {
  Serial.print("Conectando a ");
  Serial.println(ssid);
  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nWiFi conectado!");
  Serial.print("Endereço IP: ");
  Serial.println(WiFi.localIP());
}