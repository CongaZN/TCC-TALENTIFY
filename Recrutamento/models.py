# Define limites de validação usados nas pontuações percentuais dos candidatos.
from django.core.validators import MaxValueValidator, MinValueValidator
# Importa os campos necessários para descrever tabelas do banco.
from django.db import models
from tcc.validators import validate_phone

# Guarda uma vaga aberta e os dados usados para organizar seu processo seletivo.
class RecrutamentoGeral(models.Model):
    # Restringe o estado da vaga a valores que a interface conhece.
    STATUS = [
        ('Aberta', 'Aberta'),
        ('Em Análise', 'Em Análise'),
    ]

    # Dá um nome à oportunidade e fornece um rótulo padrão para vagas novas.
    titulo = models.CharField(max_length=150, default='Nova vaga')
    # Liga a vaga a um cargo e impede apagá-lo enquanto a vaga o utiliza.
    cargo = models.ForeignKey(
        'Cargos_Salarios.Cargo',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='vagas',
    )
    # Guarda o nome do departamento oficial selecionado na tela de departamentos.
    departamento = models.CharField(max_length=100, default='Tecnologia')
    # Registra o estado operacional da vaga com um valor inicial conhecido.
    status = models.CharField(max_length=20, choices=STATUS, default='Aberta')
    # Guarda a data em que o recrutamento foi registrado.
    data_recrutamento = models.DateField()
    # Guarda valores monetários com precisão decimal e um padrão de zero.
    salario = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    # Conta o número de candidatos associado ao processo.
    numero_candidatos = models.IntegerField()
    # Permite registrar requisitos e observações em texto longo, sem obrigar preenchimento.
    comentarios = models.TextField(blank=True)

    # Mostra título e data em listas administrativas e depuração.
    def __str__(self):
        return f"{self.titulo} - {self.data_recrutamento}"


# Guarda dados do candidato, currículo e resultado opcional de análise.
class Candidato(models.Model):
    # Liga a pessoa a uma vaga, mas aceita candidatos ainda sem vaga definida.
    vaga = models.ForeignKey('RecrutamentoGeral', on_delete=models.CASCADE, null=True, blank=True)
    # Guarda o nome que será exibido nos resultados de recrutamento.
    nome = models.CharField(max_length=150)
    # Valida o formato do e-mail de contato.
    email = models.EmailField()
    # Guarda telefone como texto para preservar formatação e prefixos.
    telefone = models.CharField(max_length=30, validators=[validate_phone])
    # Liga o candidato a um cargo e impede apagar o cargo enquanto houver vínculo.
    cargo = models.ForeignKey('Cargos_Salarios.Cargo', on_delete=models.PROTECT)
    # Guarda a pretensão salarial com precisão para valores monetários.
    pretensao_salarial = models.DecimalField(max_digits=10, decimal_places=2)
    # Armazena pontuação percentual opcional e rejeita valores fora de 0 a 100.
    match_ai = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )
    # Guarda uma síntese em texto, que pode ficar vazia antes da análise.
    resumo = models.TextField(blank=True)
    # Armazena o currículo enviado na pasta dedicada a documentos de candidatos.
    curriculo = models.FileField(upload_to='curriculos/', blank=True, null=True)
    # Mantém o resultado completo estruturado sem exigir um formato fixo de coluna.
    analise_ia = models.JSONField(default=dict, blank=True)
    # Indica o estado da análise com um valor inicial legível.
    status_analise = models.CharField(max_length=30, default='Não analisado')
    # Permite deixar a data de análise vazia até o processamento acontecer.
    data_analise = models.DateTimeField(null=True, blank=True)
    # Preenche a data de cadastro automaticamente na criação.
    data_cadastro = models.DateField(auto_now_add=True)

    # Expõe a pretensão pelo atributo esperado por trechos antigos do sistema.
    @property
    def salario(self):
        return type('SalarioCandidato', (), {'valor': self.pretensao_salarial})()

    # Expõe a data de cadastro sob o nome esperado por integrações existentes.
    @property
    def data_admissao(self):
        return self.data_cadastro

# Guarda métricas de recrutamento vinculadas a um departamento.
class RecrutamentoPorDepartamento(models.Model):
    # Liga o relatório ao departamento e remove o relatório se a área for apagada.
    departamento = models.ForeignKey('Cargos_Salarios.departamento', on_delete=models.CASCADE)
    # Registra a data de referência da métrica.
    data_recrutamento = models.DateField()
    # Guarda quantos candidatos participaram do processo.
    numero_candidatos = models.IntegerField()
    # Permite observações complementares sem exigir texto.
    comentarios = models.TextField(blank=True)

    # Identifica o relatório com departamento, data e quantidade.
    def __str__(self):
        return f"{self.departamento.nome} - {self.data_recrutamento} - {self.numero_candidatos}"

# Guarda métricas de recrutamento vinculadas a um colaborador.
class RecrutamentoPorColaborador(models.Model):
    # Liga a métrica ao colaborador e remove o registro se ele for apagado.
    colaborador = models.ForeignKey('Colaboradores.Colaborador', on_delete=models.CASCADE)
    # Registra a data de referência da métrica.
    data_recrutamento = models.DateField()
    # Guarda a quantidade de candidatos do processo.
    numero_candidatos = models.IntegerField()
    # Permite observações sem tornar o campo obrigatório.
    comentarios = models.TextField(blank=True)

    # Mostra colaborador, data e quantidade ao identificar este relatório.
    def __str__(self):
        return f"{self.colaborador.nome} - {self.data_recrutamento} - {self.numero_candidatos}"

# Guarda um resultado de análise associado a um colaborador.
class RelatorioDoCurriculo(models.Model):
    # Liga o relatório à pessoa analisada e remove-o se ela for apagada.
    colaborador = models.ForeignKey('Colaboradores.Colaborador', on_delete=models.CASCADE)
    # Registra quando a análise foi realizada.
    data_analise = models.DateField()
    # Guarda um rótulo curto para o resultado.
    resultado = models.CharField(max_length=100)
    # Permite registrar detalhes adicionais sem exigir observações.
    comentarios = models.TextField(blank=True)

    # Identifica o relatório com pessoa, data e resultado.
    def __str__(self):
        return f"{self.colaborador.nome} - {self.data_analise} - {self.resultado}"
    