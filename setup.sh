#!/bin/bash

# Script para configurar e preparar o ambiente do Sistema de Irrigação Inteligente
# para rodar como um serviço no Raspberry Pi.

set -e # Para o script se algum comando falhar

echo "--- Iniciando a configuração do Sistema de Irrigação Inteligente ---"

# Definir variáveis de diretório
PROJECT_DIR="/home/pi/smart_irrigation"
BACKEND_DIR="$PROJECT_DIR/backend"
VENV_DIR="$PROJECT_DIR/venv"

echo "1. Verificando a estrutura de diretórios..."
if [ ! -d "$PROJECT_DIR" ]; then
    echo "ERRO: O diretório do projeto $PROJECT_DIR não foi encontrado."
    exit 1
fi

echo "2. Criando ambiente virtual Python em $VENV_DIR..."
if [ ! -d "$VENV_DIR" ]; then
    python3 -m venv "$VENV_DIR"
    echo "Ambiente virtual criado."
else
    echo "Ambiente virtual já existe."
fi

echo "3. Ativando o ambiente virtual e instalando dependências..."
source "$VENV_DIR/bin/activate"
pip install --upgrade pip
pip install -r "$BACKEND_DIR/requirements.txt"
echo "Dependências instaladas com sucesso."

echo "4. Verificando arquivo de configuração (.env)..."
if [ ! -f "$BACKEND_DIR/.env" ]; then
    echo "AVISO: O arquivo .env não foi encontrado em $BACKEND_DIR"
    echo "Por favor, crie o arquivo .env com sua chave da API e coordenadas."
    exit 1
else
    echo "Arquivo .env encontrado."
fi

echo "5. Inicializando o banco de dados SQLite..."
cd "$BACKEND_DIR"
# O comando a seguir cria o arquivo database.db e as tabelas se não existirem
python3 -c "from app import app, db; app.app_context().push(); db.create_all()"
echo "Banco de dados inicializado."

echo "--- Configuração concluída com sucesso! ---"
echo "Agora, você pode habilitar e iniciar o serviço systemd."
echo "Execute os seguintes comandos:"
echo "sudo mv $PROJECT_DIR/smart-irrigation.service /etc/systemd/system/"
echo "sudo systemctl daemon-reload"
echo "sudo systemctl enable smart-irrigation.service"
echo "sudo systemctl start smart-irrigation.service"
echo ""
echo "Para verificar o status do serviço: sudo systemctl status smart-irrigation.service"

deactivate