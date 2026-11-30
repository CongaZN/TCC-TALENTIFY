# Importa os campos usados para definir tabelas e relações do banco.
from django.db import models
from tcc.validators import validate_phone

# Reaproveita os modelos de cargos e salários para manter relações consistentes.
from Cargos_Salarios.models import Cargo, Salario


# Guarda dados pessoais, vínculo profissional e estado do colaborador.
class Colaborador(models.Model):
    # Armazena o nome com limite adequado para formulários e banco.
    nome = models.CharField(max_length=100)
    # Mantém o CPF com 11 caracteres e impede duplicidade entre pessoas.
    cpf = models.CharField(max_length=11, unique=True)
    # Valida formato de e-mail e impede que duas pessoas compartilhem o mesmo endereço.
    email = models.EmailField(unique=True)
    # Registra quando a pessoa começou a trabalhar na empresa.
    data_admissao = models.DateField()
    # Permite guardar a data de desligamento apenas quando houver uma.
    data_demissao = models.DateField(null=True, blank=True)
    # Guarda a data necessária para informações pessoais do colaborador.
    data_nascimento = models.DateField()
    # Mantém o telefone em texto para preservar formatação e prefixos.
    telefone = models.CharField(max_length=15, validators=[validate_phone])
    # Indica se a pessoa está ativa sem apagar seus dados históricos.
    status = models.BooleanField(default=True)
    # Armazena uma foto opcional na pasta destinada a colaboradores.
    foto = models.ImageField(upload_to='fotos_colaboradores/', null=True, blank=True)

    # Liga a pessoa a um cargo e protege o cargo contra remoção enquanto há vínculo.
    cargo = models.ForeignKey(
        Cargo,
        on_delete=models.PROTECT,
        related_name='colaboradores',
    )
    # Liga a pessoa a um salário e preserva o registro salarial usado no histórico.
    salario = models.ForeignKey(
        Salario,
        on_delete=models.PROTECT,
        related_name='colaboradores',
    )


    # Usa o nome da pessoa para identificá-la em listas e ferramentas do Django.
    def __str__(self):
        return self.nome

# Adiciona consultas reutilizáveis à coleção de colaboradores.
class ColaboradorQuerySet(models.QuerySet):
    # Filtra pessoas por nome ou cargo quando há termo de busca.
    def buscar(self, termo):
        # Sem termo, devolve toda a consulta sem aplicar filtro.
        if not termo:
            return self.all()
        # Procura texto parcial sem diferenciar maiúsculas em nome ou cargo.
        return self.filter(
            models.Q(nome__icontains=termo) |
            models.Q(cargo__nome__icontains=termo)
        )
    
# Expõe as consultas personalizadas por meio de um manager do modelo.
class ColaboradorManager(models.Manager):
    # Garante que a consulta padrão use o QuerySet com buscar().
    def get_queryset(self):
        return ColaboradorQuerySet(self.model, using=self._db)

    # Encaminha a busca para o QuerySet personalizado.
    def buscar(self, termo):
        return self.get_queryset().buscar(termo)

# Guarda uma bonificação recebida por um colaborador em determinada data.
class Bonificacao(models.Model):
    # Liga a bonificação à pessoa e apaga o registro se ela for removida.
    colaborador = models.ForeignKey(Colaborador, on_delete=models.CASCADE)
    # Registra o valor monetário da bonificação com precisão de centavos.
    valor = models.DecimalField(max_digits=10, decimal_places=2)
    # Registra quando o pagamento ou reconhecimento ocorreu.
    data = models.DateField()

    # Resume valor, pessoa e data quando a bonificação aparece em listas.
    def __str__(self):
        return f"Bonificação de {self.valor} para {self.colaborador.nome} em {self.data}"
    
# Guarda arquivos de currículo enviados para colaboradores.
class Curriculo(models.Model):
    # Liga o arquivo à pessoa e remove o registro se ela for apagada.
    colaborador = models.ForeignKey(Colaborador, on_delete=models.CASCADE)
    # Salva o arquivo na pasta de mídia reservada para currículos.
    arquivo = models.FileField(upload_to='curriculos/')
    # Registra automaticamente quando o arquivo foi enviado.
    data_upload = models.DateTimeField(auto_now_add=True)

    # Identifica o currículo pela pessoa e pela data de envio.
    def __str__(self):
        return f"Currículo de {self.colaborador.nome} - {self.data_upload}"