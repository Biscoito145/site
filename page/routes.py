import secrets
import os
import requests
from PIL import Image, ImageOps
from page import app, bcrypt, database
from flask import render_template, flash, redirect, url_for, request, abort
from page.forms import FormLogin, FormEditarPerfil, FormContato, FormCriarPost, FormEditarPost
from page.models import Usuario, Post
from flask_login import login_user, logout_user, current_user, login_required
from dotenv import load_dotenv
from pathlib import Path

env_path = Path(__file__).resolve().parent / '.env'
load_dotenv(dotenv_path=env_path)

MAILGUN_DOMAIN=os.getenv("MAILGUN_DOMAIN")
MAILGUN_API_KEY=os.getenv(("MAILGUN_API_KEY"))

@app.route("/")
def home():
    posts = Post.query.order_by(Post.id.desc())
    return render_template("home.html", posts=posts)



def enviar_email_mailgun(nome, email_usuario, mensagem):
    url = f"https://api.mailgun.net/v3/{MAILGUN_DOMAIN}/messages"
    auth = ("api", MAILGUN_API_KEY)
    data = {
        "from": f"Site - <contato@{MAILGUN_DOMAIN}>",
        "to": ["peixesapeca@usp.br"],  # Onde você quer receber
        "subject": "Novo contato do Site",
        "text": f"Nome: {nome}\nE-mail: {email_usuario}\n\nMensagem:\n{mensagem}"
    }

    response = requests.post(url, auth=auth, data=data)
    return response

@app.route("/contato", methods=["GET", "POST"])
def contato():
    form_contato = FormContato()
    if form_contato.validate_on_submit():
        nome = form_contato.nome.data
        email = form_contato.email.data
        msg_texto = form_contato.mensagem.data
        resposta = enviar_email_mailgun(nome, email, msg_texto)

        if resposta.status_code == 200:

            flash("Mensagem enviada com sucesso! Você será respondido em breve.", "alert-success")
        else:
            flash("Erro ao enviar e-mail. Escreva para: peixesapeca@usp.br para reportar ou Tente novamente mais tarde.", "alert-danger")

        return redirect(url_for('home'))

    return render_template("contato.html", form_contato=form_contato)

@app.route("/sobre")
def dev():
    devs = Usuario.query.all()
    return render_template("user.html", devs=devs)

@app.route("/login", methods=['GET', 'POST'])
def login():
    form_login = FormLogin()
    if form_login.validate_on_submit():
        email = form_login.email.data
        user = Usuario.query.filter_by(email=email).first()
        if user and bcrypt.check_password_hash(user.senha, form_login.senha.data):
            login_user(user, remember=form_login.lembrar_dados.data)
            flash(f"Login Feito Com Sucesso No Email: {form_login.email.data}.", "alert-success")
            par_next = request.args.get("next")
            if par_next:
                return redirect(par_next)
            else:
                return redirect(url_for('home'))
        else:
            flash(f"E-mail ou Senha Incorretos!", "alert-danger")
    return render_template("login.html", form_login=form_login)


@app.route("/sair")
@login_required
def sair():
    logout_user()
    flash(f"Logout Realizado Com Sucesso!", "alert-success")
    return redirect(url_for('home'))

@app.route("/perfil")
@login_required
def perfil():
    foto_perfil = url_for("static", filename='foto_perfil/{}'.format(current_user.foto_perfil) )
    return render_template("perfil.html", foto_perfil=foto_perfil)


def salvar_arquivo(arquivo, pasta):
    code = secrets.token_hex(10)
    nome,extensao = os.path.splitext(arquivo.filename)
    nome_arquivo = nome + code + extensao
    caminho_completo = os.path.join(app.root_path, 'static/{}'.format(pasta), nome_arquivo)
    # adiciono o código
    # redimensiono a imagem
    extensao = extensao.lower()
    if extensao in ['png', 'jpg', 'jpeg']:
        tamanho_alvo = (400, 400)
        img_aberta = Image.open(arquivo)
        new_image = ImageOps.fit(img_aberta, tamanho_alvo, Image.LANCZOS)
        new_image.save(caminho_completo, optimize=True, quality=85)    # salvo
    else:
        arquivo.save(caminho_completo)
    return nome_arquivo


@app.route("/post/criar", methods=["GET", "POST"])
@login_required
def criar_post():
    form_criarpost = FormCriarPost()
    if form_criarpost.validate_on_submit():
        if form_criarpost.file.data:
            name_file = salvar_arquivo(form_criarpost.file.data, "postagens")
            post = Post(titulo=form_criarpost.titulo.data, corpo=form_criarpost.texto.data,
                        file=name_file, autor=current_user)
        else:
            post = Post(titulo=form_criarpost.titulo.data, corpo=form_criarpost.texto.data, file=form_criarpost.file.data, autor=current_user)
        Post.query.session.add(post)
        Post.query.session.commit()
        flash(f"Post Criado com Sucesso!", "alert-success")
        return redirect(url_for("home"))
    return render_template("criarpost.html", form_criarpost=form_criarpost)


@app.route("/perfil/editar", methods=['GET', 'POST'])
@login_required
def editar_perfil():
    form_editarperfil = FormEditarPerfil()
    if form_editarperfil.validate_on_submit():
        current_user.email = form_editarperfil.email.data
        current_user.username = form_editarperfil.nome_usuario.data
        if form_editarperfil.foto_perfil.data:
            caminho_completo = os.path.join(app.root_path, 'static/foto_perfil', current_user.foto_perfil)
            os.remove(caminho_completo)
            file_name = salvar_arquivo(form_editarperfil.foto_perfil.data, "foto_perfil")
            current_user.foto_perfil = file_name
        database.session.commit()
        flash("Perfil Alterado com sucesso!", "alert-success")
        return redirect(url_for("perfil"))

    elif request.method == "GET":
        form_editarperfil.email.data = current_user.email
        form_editarperfil.nome_usuario.data = current_user.username
    foto_perfil = url_for("static", filename='foto_perfil/{}'.format(current_user.foto_perfil) )
    return render_template("editarperfil.html", foto_perfil=foto_perfil, form_editarperfil=form_editarperfil)


@app.route("/post/<post_id>", methods=["GET", "POST"])
def exibir_post(post_id):
    post = Post.query.get(post_id)
    form = FormEditarPost()
    if form.validate_on_submit():
        post.titulo = form.titulo.data
        post.corpo = form.texto.data
        if form.file.data:
            name = salvar_arquivo(form.file.data, "postagens")
            post.file = name
        else:
            if form.boolean_cancelar_arquivo.data:
                if post.file:
                    caminho_completo = os.path.join(app.root_path, 'static/postagens', post.file)
                    os.remove(caminho_completo)
                    post.file = None

        database.session.commit()
        flash(f"Post Alterado com Sucesso!", "alert-success")
        return redirect(url_for("home"))

    elif request.method == "GET":
        form.titulo.data = post.titulo
        form.texto.data = post.corpo

    return render_template('post.html', post=post, form=form)

@app.route("/post/<post_id>/excluir", methods=["GET", "POST"])
@login_required
def excluir_post(post_id):
    post = Post.query.get(post_id)
    if current_user == post.autor:
        if post.file:
            caminho_completo = os.path.join(app.root_path, 'static/postagens', post.file)
            os.remove(caminho_completo)
        database.session.delete(post)
        database.session.commit()
        flash(f"Post Excluído com Sucesso!", "alert-danger")
        return redirect(url_for('home'))
    else:
        abort(403)
