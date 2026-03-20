document.addEventListener('DOMContentLoaded', function() {
    const selectEspecialidade = document.getElementById('select-especialidade');
    const selectMedico = document.getElementById('select-medico');

    // Escuta a mudança na Especialidade
    selectEspecialidade.addEventListener('change', function() {
        const especialidade = this.value;

        // Feedback visual imediato
        selectMedico.innerHTML = '<option value="" disabled selected>Carregando médicos...</option>';

        // Busca os médicos no Flask usando a rota que já criamos
        fetch(`/get_medicos/${especialidade}`)
            .then(response => {
                if (!response.ok) throw new Error('Erro ao buscar médicos');
                return response.json();
            })
            .then(data => {
                // Limpa e prepara o select de médicos
                selectMedico.innerHTML = '<option value="" disabled selected>Escolha o médico</option>';

                if (data.medicos.length === 0) {
                    selectMedico.innerHTML = '<option value="" disabled>Nenhum médico nesta área</option>';
                    return;
                }

                // Preenche com os médicos retornados do banco
                data.medicos.forEach(medico => {
                    const option = document.createElement('option');
                    option.value = medico.id;
                    option.textContent = medico.nome;
                    selectMedico.appendChild(option);
                });
            })
            .catch(err => {
                console.error(err);
                selectMedico.innerHTML = '<option value="" disabled selected>Erro ao carregar</option>';
            });
    });
});