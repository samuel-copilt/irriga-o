// ... (restante do código script.js)

newCropFormElement.addEventListener('submit', async (e) => {
    e.preventDefault();
    const submitButton = e.target.querySelector('button[type="submit"]');
    const originalText = submitButton.textContent;
    submitButton.textContent = "Salvando...";
    submitButton.disabled = true;

    const newCrop = {
        name: document.getElementById('cropName').value,
        min_moisture: parseFloat(document.getElementById('cropMinMoisture').value),
        ideal_moisture: parseFloat(document.getElementById('cropIdealMoisture').value),
        check_frequency_hours: parseInt(document.getElementById('cropFrequency').value),
        irrigation_duration_seconds: parseInt(document.getElementById('cropDuration').value)
    };

    try {
        const response = await fetch(`${API_URL}/crops`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(newCrop)
        });
        if (response.ok) {
            addCropForm.classList.add('hidden');
            e.target.reset(); // Limpa o formulário
            loadCrops(); // Recarrega a lista de culturas
        } else {
            alert("Erro ao salvar a cultura. Verifique os dados e tente novamente.");
        }
    } catch (error) {
        console.error('Erro ao adicionar cultura:', error);
        alert("Erro de conexão. Não foi possível salvar a cultura.");
    } finally {
        submitButton.textContent = originalText;
        submitButton.disabled = false;
    }
});

// ... (restante do código script.js)