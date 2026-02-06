from flask_wtf import FlaskForm
from wtforms import  SubmitField, StringField, PasswordField, BooleanField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, ValidationError
from flask_wtf.file import FileField, FileAllowed
from page.models import Usuario
from flask_login import current_user


class FormLogin(FlaskForm):
    email = StringField("E-mail ", validators=[DataRequired(), Email(), Length(1,990)])
    senha = PasswordField("Senha", validators=[DataRequired(), Length(10, 100)])
    lembrar_dados = BooleanField("Lembrar Dados de Acesso")
    botao_submit_login = SubmitField("Fazer Login")

class FormEditarPerfil(FlaskForm):
    email = StringField("E-mail ", validators=[DataRequired(), Email(), Length(1,990)])
    nome_usuario = StringField(label="Username", validators=[DataRequired()])
    foto_perfil = FileField('Atualizar Foto de Perfil', validators=[FileAllowed(['jpeg','jpg', 'png', 'gif', 'mp4', 'mov', 'avi', 'wmv', 'mkv', 'webm', 'svg' ])])
    botao_submit_editar_perfil = SubmitField("Confirmar Edição")

    def validate_email(self, email):
        if email.data != current_user.email:
            user = Usuario.query.filter_by(email=email.data).first()
            if user:
                raise ValidationError("E-mail já cadastrado. Use outro")


class FormContato(FlaskForm):
    nome = StringField(label="Nome", validators=[DataRequired()])
    email = StringField("E-mail", validators=[DataRequired(), Email(), Length(1,999)])
    mensagem = TextAreaField("Mensagem", validators=[DataRequired()])
    botao_submit_contato = SubmitField("Enviar Mensagem")

class FormCriarPost(FlaskForm):
    titulo = StringField(label="Título")
    texto = TextAreaField(label="Texto")
    file = FileField('Inserir Arquivo', validators=[FileAllowed(['mp3','jpeg','jpg', 'png', 'gif', 'mp4', 'mov', 'avi', 'wmv', 'mkv', 'webm', 'svg', 'webp', 'txt', 'wav', 'pdf', 'xlsx', 'exe', 'pptx','pptm', 'ppsx'])])
    botao_submit_criarpost = SubmitField(label="Publicar")

class FormEditarPost(FlaskForm):
    titulo = StringField(label="Título")
    texto = TextAreaField(label="Texto")
    file = FileField('Inserir Arquivo', validators=[FileAllowed(['mp3','jpeg','jpg', 'png', 'gif', 'mp4', 'mov', 'avi', 'wmv', 'mkv', 'webm', 'svg', 'webp', 'txt', 'wav', 'pdf', 'xlsx', 'exe', 'pptx','pptm', 'ppsx'])])
    boolean_cancelar_arquivo = BooleanField("Remover Anexo")
    botao_submit_criarpost = SubmitField("Salvar Mudanças")