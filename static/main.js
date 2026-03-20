document.addEventListener('DOMContentLoaded', function() {
    // Pegando os elementos do HTML pelos IDs que definimos
    const selectEspecialidade = document.getElementById('select-especialidade');
    const selectMedico = document.getElementById('select-medico');
    const inputData = document.getElementById('input-data');
    const containerHorarios = document.getElementById('container-horarios');

    // 1. Quando mudar a Especialidade -> Busca Médicos
    selectEspecialidade.addEventListener('change', function() {
       // Dentro do selectEspecialidade.addEventListener...
const especialidade = this.value;

fetch(`/get_medicos/${especialidade}`)
    .then(response => {
        if (!response.ok) throw new Error('Erro na rede');
        return response.json();
    })
    .then(data => {
        // LIMPA O CARREGANDO AQUI
        selectMedico.innerHTML = '<option value="" disabled selected>Selecione o Doutor</option>';

        // Verifica se 'medicos' existe no que o Flask mandou
        const lista = data.medicos || data; 

        if (lista.length === 0) {
            selectMedico.innerHTML = '<option value="" disabled>Nenhum médico encontrado</option>';
            return;
        }

        lista.forEach(medico => {
            selectMedico.innerHTML += `<option value="${medico.id}">${medico.nome}</option>`;
        });
    })
    .catch(err => {
        console.error("Erro:", err);
        selectMedico.innerHTML = '<option value="" disabled selected>Erro ao carregar</option>';
    });

    // 2. Função para buscar Horários (chamada pela Data ou pelo Médico)
    function carregarHorarios() {
        const medicoId = selectMedico.value;
        const dataEscolha = inputData.value;

        // Só busca se tiver o médico e a data selecionados
        if (!medicoId || !dataEscolha) return;

        containerHorarios.innerHTML = '<p class="w3-center">Buscando horários...</p>';

        fetch(`/get_horarios/${medicoId}/${dataEscolha}`)
            .then(response => response.json())
            .then(data => {
                containerHorarios.innerHTML = ''; // Limpa a mensagem de busca

                if (data.horarios.length === 0) {
                    containerHorarios.innerHTML = '<p class="w3-center w3-text-grey">Nenhum horário disponível para esta seleção.</p>';
                    return;
                }

                // Desenha cada card de horário na tela
                data.horarios.forEach(h => {
                    containerHorarios.innerHTML += `
                        <div class="w3-col m4 w3-margin-bottom">
                            <div class="w3-card-4 w3-white">
                                <div class="w3-container w3-center">
                                    <h3>${h.hora}</h3>
                                    <p class="w3-text-green">Disponível</p>
                                    <form action="/confirmar_agendamento" method="POST">
                                        <input type="hidden" name="id_horario" value="${h.id}">
                                        <button type="submit" class="w3-button w3-blue w3-round-large w3-margin-bottom">
                                            <i class="fa fa-check"></i> Agendar
                                        </button>
                                    </form>
                                </div>
                            </div>
                        </div>`;
                });
            })
            .catch(err => console.error("Erro ao buscar horários:", err));
    }

    // Escuta mudanças no médico e na data para disparar a busca de horários
    selectMedico.addEventListener('change', carregarHorarios);
    inputData.addEventListener('change', carregarHorarios);
})});