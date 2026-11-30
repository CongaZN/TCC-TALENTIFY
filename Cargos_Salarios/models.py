# Importa os campos que definem tabelas e relações no banco Django.
from django.db import models


# Guarda os dados profissionais e salariais de um cargo.
class Cargo(models.Model):
    # Identifica o cargo e limita o tamanho do nome armazenado.
    nome = models.CharField(max_length=100)
    # Guarda a descrição das responsabilidades do cargo.
    descricao = models.TextField()
    # Registra o salário-base atual com precisão de centavos.
    salario_base = models.DecimalField(max_digits=10, decimal_places=2)
    # Guarda o nível e oferece um padrão para registros novos.
    nivel = models.CharField(max_length=50, default='Técnico (Y2)')
    # Permite guardar referência de mercado sem obrigar um valor inicial.
    salario_mercado = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    # Define a chave principal grande para identificar o registro no banco.
    id = models.BigAutoField(primary_key=True) 

    # Mostra o nome do cargo em listas e ferramentas do Django.
    def __str__(self):
        return self.nome

    # Calcula em porcentagem a diferença entre salário-base e mercado.
    @property
    def fator_mercado(self):
        # Sem referência de mercado, não existe base para calcular diferença.
        if not self.salario_mercado:
            return None
        # Compara o valor da empresa com a referência de mercado.
        return ((self.salario_base - self.salario_mercado) / self.salario_mercado) * 100

    # Traduz a diferença salarial em uma classificação para a interface.
    @property
    def status_estrategico(self):
        # Calcula uma vez a diferença que será usada pelos limites abaixo.
        fator = self.fator_mercado
        # Explica que falta referência para classificar a posição do cargo.
        if fator is None:
            return 'Sem referência'
        # Considera competitivo quando o salário supera a referência em pelo menos 3%.
        if fator >= 3:
            return 'Competitivo'
        # Considera equilibrado quando a diferença está entre -3% e 3%.
        if fator >= -3:
            return 'Equilibrado'
        # Classifica salários abaixo da faixa equilibrada como necessidade de ajuste.
        return 'Ajuste Necessário'

# Guarda um valor salarial com seu período de vigência.
class Salario(models.Model):
    # Armazena o valor monetário com duas casas decimais.
    valor = models.DecimalField(max_digits=10, decimal_places=2)
    # Marca quando este valor começa a valer.
    data_inicio = models.DateField()
    # Permite registrar o fim posteriormente, deixando-o vazio enquanto vigente.
    data_fim = models.DateField(null=True, blank=True)
    # Define uma chave principal grande para o registro salarial.
    id = models.BigAutoField(primary_key=True) 

    # Mostra valor e período para identificar o salário em listas.
    def __str__(self):
        return f"{self.valor} ({self.data_inicio} - {self.data_fim})"

# Guarda o nome e a descrição de uma área organizacional.
class Departamento(models.Model):
    # Identifica a área e limita o tamanho do nome.
    nome = models.CharField(max_length=100)
    # Guarda responsabilidades e informações da área em texto longo.
    descricao = models.TextField()

    # Usa o nome como representação legível do departamento.
    def __str__(self):
        return self.nome

# Liga cargos a departamentos, permitindo várias associações.
class Cargo_Departamento(models.Model):
    # Aponta para o cargo e remove o vínculo se o cargo for apagado.
    cargo = models.ForeignKey(Cargo, on_delete=models.CASCADE)
    # Aponta para o departamento e remove o vínculo se a área for apagada.
    departamento = models.ForeignKey(Departamento, on_delete=models.CASCADE)

    # Mostra os dois lados do vínculo ao identificar o registro.
    def __str__(self):
        return f"{self.cargo.nome} - {self.departamento.nome}"
    
# Liga um registro salarial à área a que ele se aplica.
class Salario_Departamento(models.Model):
    # Aponta para o salário associado ao departamento.
    salario_base = models.ForeignKey(Salario, on_delete=models.CASCADE)
    # Aponta para o departamento que usa este valor salarial.
    departamento = models.ForeignKey(Departamento, on_delete=models.CASCADE)

    # Mostra salário e departamento para reconhecer a associação.
    def __str__(self):
        return f"{self.salario_base.valor} - {self.departamento.nome}"

