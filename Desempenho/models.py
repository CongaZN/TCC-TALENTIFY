# Importa campos e relações usados para guardar avaliações no banco.
from django.db import models


# Guarda uma média de desempenho geral em uma data de avaliação.
class DesempenhoGeral(models.Model):
    # Registra quando a avaliação geral foi realizada.
    data_avaliacao = models.DateField()
    # Armazena a média com precisão decimal adequada a notas.
    pontuacao_media = models.DecimalField(max_digits=5, decimal_places=2)
    # Permite registrar observações sem tornar o campo obrigatório.
    comentarios = models.TextField(blank=True)

    # Identifica a avaliação pelo dia e pela média calculada.
    def __str__(self):
        return f"{self.data_avaliacao} - {self.pontuacao_media}"
    
    
# Guarda média de desempenho vinculada a um departamento.
class DesempenhoPorDepartamento(models.Model):
    # Liga a avaliação à área e remove o registro se ela for apagada.
    departamento = models.ForeignKey('Cargos_Salarios.departamento', on_delete=models.CASCADE)
    # Registra a data em que a área foi avaliada.
    data_avaliacao = models.DateField()
    # Armazena a nota média da área com duas casas decimais.
    pontuacao_media = models.DecimalField(max_digits=5, decimal_places=2)
    # Permite adicionar contexto sem exigir observações.
    comentarios = models.TextField(blank=True)

    # Mostra área, data e média ao identificar a avaliação.
    def __str__(self):
        return f"{self.departamento.nome} - {self.data_avaliacao} - {self.pontuacao_media}"


# Guarda uma nota individual de desempenho vinculada a uma pessoa.
class DesempenhoPorColaborador(models.Model):
    # Liga a avaliação à pessoa e apaga o registro se ela for removida.
    colaborador = models.ForeignKey('Colaboradores.Colaborador', on_delete=models.CASCADE)
    # Registra quando a avaliação individual foi realizada.
    data_avaliacao = models.DateField()
    # Guarda a nota individual com precisão decimal.
    pontuacao = models.DecimalField(max_digits=5, decimal_places=2)
    # Permite comentários complementares sem obrigar texto.
    comentarios = models.TextField(blank=True)

    # Identifica a avaliação por pessoa, data e pontuação.
    def __str__(self):
        return f"{self.colaborador.nome} - {self.data_avaliacao} - {self.pontuacao}"