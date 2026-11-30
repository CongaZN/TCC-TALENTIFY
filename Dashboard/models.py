# Importa tipos de campo, consultas e relações usados nos modelos deste app.
from django.db import models

# Adiciona uma busca reutilizável a consultas relacionadas a colaboradores.
class ColaboradorQuerySet(models.QuerySet):
    # Filtra a consulta por texto de nome ou cargo.
    def buscar(self, termo):
        # Sem termo, mantém todos os registros da consulta.
        if not termo:
            return self.all()
        # Procura correspondências parciais ignorando maiúsculas e combina os critérios com OR.
        return self.filter(
            models.Q(nome__icontains=termo) | 
            models.Q(cargo__icontains=termo)
        )

# Disponibiliza os filtros personalizados no manager do modelo.
class ColaboradorManager(models.Manager):
    # Faz consultas padrão usarem o QuerySet que contém buscar().
    def get_queryset(self):
        return ColaboradorQuerySet(self.model, using=self._db)

    # Encaminha o atalho de busca para o QuerySet personalizado.
    def buscar(self, termo):
        return self.get_queryset().buscar(termo)

# Guarda um indicador ou conjunto de dados exibido no painel.
class Dashboard(models.Model):
    # Identifica o painel pelo nome mostrado à pessoa usuária.
    nome = models.CharField(max_length=100)
    # Guarda um total monetário ou numérico com casas decimais.
    total = models.DecimalField(max_digits=10, decimal_places=2)
    # Registra automaticamente quando o painel foi criado.
    criado_em = models.DateTimeField(auto_now_add=True)
    # Guarda uma descrição explicativa em texto longo.
    descricao = models.TextField()
    # Liga várias pessoas a este painel e permite navegar da pessoa aos painéis relacionados.
    colaboradores = models.ManyToManyField('Colaboradores.Colaborador', related_name='dashboards')

    # Usa o nome como identificação legível do registro.
    def __str__(self):
        return self.nome

# Registra quem exportou um relatório, quando e em qual formato.
class ExportarRelatorio(models.Model):
    # Liga a exportação à pessoa e apaga o registro se ela for removida.
    colaborador = models.ForeignKey('Colaboradores.Colaborador', on_delete=models.CASCADE)
    # Registra automaticamente o horário da exportação.
    data_exportacao = models.DateTimeField(auto_now_add=True)
    # Restringe a exportação aos formatos aceitos pela interface.
    formato = models.CharField(max_length=10, choices=[('PDF', 'PDF'), ('CSV', 'CSV')])

    # Resume pessoa, horário e formato para identificar a exportação.
    def __str__(self):
        return f"{self.colaborador.nome} - {self.data_exportacao} - {self.formato}"
    
# Guarda a taxa salarial registrada para um departamento.
class TaxaSalarialPorDepartamento(models.Model):
    # Liga a taxa à área e remove o registro se o departamento for apagado.
    departamento = models.ForeignKey('Cargos_Salarios.departamento', on_delete=models.CASCADE)
    # Guarda a taxa em formato decimal com duas casas.
    taxa_salarial = models.DecimalField(max_digits=5, decimal_places=2)

    # Mostra área e taxa ao identificar o registro.
    def __str__(self):
        return f"{self.departamento.nome} - {self.taxa_salarial}"


# Guarda uma mensagem recente que o dashboard pode mostrar como atividade.
class Atividade(models.Model):
    # Armazena o texto curto apresentado no histórico.
    mensagem = models.CharField(max_length=255)
    # Categoriza a atividade e usa Sistema quando não há categoria informada.
    categoria = models.CharField(max_length=60, default='Sistema')
    # Registra automaticamente quando a atividade foi criada.
    criado_em = models.DateTimeField(auto_now_add=True)

    # Define a ordem padrão para mostrar primeiro a atividade mais recente.
    class Meta:
        ordering = ['-criado_em']

    # Usa a mensagem como representação legível da atividade.
    def __str__(self):
        return self.mensagem


# Guarda sinais recentes para calcular quais administradores estão online.
class AdministradorPresenca(models.Model):
    # Identifica a conta que enviou o sinal de presença.
    usuario_nome = models.CharField(max_length=150)
    # Diferencia sessões e abas para encerrar presença no momento certo.
    sessao_key = models.CharField(max_length=100)
    # Atualiza automaticamente o instante do último sinal.
    ultimo_sinal = models.DateTimeField(auto_now=True)

    # Impede duplicar o mesmo usuário na mesma sessão ou aba.
    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['usuario_nome', 'sessao_key'], name='unique_admin_presence_session'),
        ]

    # Mostra conta e chave de sessão ao identificar o sinal.
    def __str__(self):
        return f'{self.usuario_nome} ({self.sessao_key})'
    