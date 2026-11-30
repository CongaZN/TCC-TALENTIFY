from django.core.validators import RegexValidator


validate_phone = RegexValidator(
    regex=r'^(?=.*\d)[0-9()+.\-\s]+$',
    message='Informe um telefone com números; letras não são permitidas.',
)
