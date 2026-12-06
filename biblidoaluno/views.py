from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.db import transaction
from django.db.models import Q, Count
from django.utils import timezone
from .models import Autor, Livro, Emprestimo, Saga
from .forms import AutorForm, LivroForm, EmprestimoForm


# --- AUTENTICAÇÃO (RF01) ---
def cadastro_usuario(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            usuario = form.save()
            login(request, usuario)
            messages.success(request, "Cadastro realizado com sucesso! Bem-vindo ao BiblioFácil.")
            return redirect('biblidoaluno:home')
        else:
            messages.error(request, "Erro no cadastro. Verifique as regras de senha e tente novamente.")
    else:
        form = UserCreationForm()
    return render(request, 'biblidoaluno/cadastro.html', {'form': form})


# --- LISTAGEM, PESQUISA E CONSULTAS ORM (RF04 / RF09) ---
def home_view(request):
    busca = request.GET.get('busca', '').strip()

    categorias_info = []
    icones_categorias = {
        'Ficcao': ('📖', 'Romances, contos, aventuras e obras literárias.'),
        'Didatico': ('📐', 'Livros de apoio escolar, gramática e ciências.'),
        'Historia': ('🏛️', 'História geral, do Brasil, biografias e sociedade.'),
        'Geral': ('📚', 'Enciclopédias, artes, filosofia e temas diversos.'),
    }

    for codigo, nome_exibicao in Livro.CATEGORIAS:
        total_obras = Livro.objects.filter(categoria=codigo).count()
        total_autores = Autor.objects.filter(livros__categoria=codigo).distinct().count()
        icone, desc = icones_categorias.get(codigo, ('📚', ''))
        categorias_info.append({
            'codigo': codigo,
            'nome': nome_exibicao,
            'icone': icone,
            'descricao': desc,
            'total_obras': total_obras,
            'total_autores': total_autores,
        })

    resultados_livros = None
    resultados_sagas = None
    resultados_autores = None

    if busca:
        resultados_livros = Livro.objects.select_related('autor').filter(
            Q(titulo__icontains=busca) | Q(autor__nome__icontains=busca)
        )
        resultados_sagas = Saga.objects.filter(
            Q(nome__icontains=busca) | Q(volumes__titulo__icontains=busca) | Q(volumes__autor__nome__icontains=busca)
        ).distinct()
        resultados_autores = Autor.objects.filter(
            Q(nome__icontains=busca) | Q(nacionalidade__icontains=busca)
        ).distinct()

    emprestimos_ativos = Emprestimo.objects.select_related(
        'livro', 'matricula', 'matricula__aluno', 'matricula__turma', 'matricula__turma__serie'
    ).filter(devolvido=False)

    total_livros = Livro.objects.count()
    livros_disponiveis_count = Livro.objects.filter(quantidade_disponivel__gt=0).count()

    return render(request, 'biblidoaluno/home.html', {
        'categorias_info': categorias_info,
        'busca': busca,
        'resultados_livros': resultados_livros,
        'resultados_sagas': resultados_sagas,
        'resultados_autores': resultados_autores,
        'emprestimos_ativos': emprestimos_ativos,
        'total_livros': total_livros,
        'livros_disponiveis_count': livros_disponiveis_count,
    })


def autores_por_categoria(request, nome_categoria):
    categorias_dict = dict(Livro.CATEGORIAS)
    nome_exibicao = categorias_dict.get(nome_categoria, nome_categoria)

    autores = Autor.objects.filter(
        livros__categoria=nome_categoria
    ).annotate(
        qtd_livros=Count('livros', filter=Q(livros__categoria=nome_categoria), distinct=True)
    ).distinct().order_by('nome')

    return render(request, 'biblidoaluno/autores_categoria.html', {
        'codigo_categoria': nome_categoria,
        'nome_categoria': nome_exibicao,
        'autores': autores,
    })


def obras_por_autor(request, nome_categoria, autor_slug):
    categorias_dict = dict(Livro.CATEGORIAS)
    nome_exibicao = categorias_dict.get(nome_categoria, nome_categoria)
    autor = get_object_or_404(Autor, slug=autor_slug)

    livros_avulsos = Livro.objects.filter(
        autor=autor,
        categoria=nome_categoria,
        saga__isnull=True
    ).order_by('titulo')

    sagas = Saga.objects.filter(
        volumes__autor=autor,
        volumes__categoria=nome_categoria
    ).distinct().order_by('nome')

    return render(request, 'biblidoaluno/obras_autor.html', {
        'codigo_categoria': nome_categoria,
        'nome_categoria': nome_exibicao,
        'autor': autor,
        'livros': livros_avulsos,
        'sagas': sagas,
    })


def detalhe_saga(request, slug):
    saga = get_object_or_404(Saga.objects.prefetch_related('volumes', 'volumes__autor'), slug=slug)
    volumes = saga.volumes.all().order_by('numero_volume', 'ano_publicacao')
    return render(request, 'biblidoaluno/detalhe_saga.html', {
        'saga': saga,
        'volumes': volumes,
    })


def detalhe_livro(request, slug):
    livro = get_object_or_404(Livro.objects.select_related('autor'), slug=slug)
    return render(request, 'biblidoaluno/detalhe.html', {'livro': livro})


# --- CRUD PROTEGIDO POR LOGIN (RF02 / RF08) ---
@staff_member_required
def cadastrar_autor(request):
    if request.method == 'POST':
        form = AutorForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Autor cadastrado com sucesso!")
            return redirect('biblidoaluno:cadastrar_livro')
    else:
        form = AutorForm()
    return render(request, 'biblidoaluno/form_generico.html', {'form': form, 'titulo_pagina': 'Cadastrar Novo Autor'})


@staff_member_required
def cadastrar_livro(request):
    if request.method == 'POST':
        form = LivroForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Livro adicionado ao acervo!")
            return redirect('biblidoaluno:home')
        else:
            messages.error(request, "Verifique os erros no formulário.")
    else:
        form = LivroForm()
    return render(request, 'biblidoaluno/form_generico.html', {'form': form, 'titulo_pagina': 'Cadastrar Novo Livro'})


@staff_member_required
def editar_livro(request, slug):
    livro = get_object_or_404(Livro, slug=slug)
    if request.method == 'POST':
        form = LivroForm(request.POST, instance=livro)
        if form.is_valid():
            form.save()
            messages.success(request, f"O livro '{livro.titulo}' foi atualizado!")
            return redirect('biblidoaluno:home')
    else:
        form = LivroForm(instance=livro)
    return render(request, 'biblidoaluno/form_generico.html', {'form': form, 'titulo_pagina': f'Editar: {livro.titulo}'})


@staff_member_required
def excluir_livro(request, slug):
    livro = get_object_or_404(Livro, slug=slug)
    if request.method == 'POST':
        titulo = livro.titulo
        livro.delete()
        messages.success(request, f"Livro '{titulo}' removido do sistema.")
        return redirect('biblidoaluno:home')
    return render(request, 'biblidoaluno/confirmar_exclusao.html', {'livro': livro})


@login_required
def registrar_emprestimo(request):
    serie_id = request.GET.get('serie') or request.POST.get('filtro_serie')

    if request.method == 'POST':
        form = EmprestimoForm(request.POST, serie_id=serie_id)
        if form.is_valid():
            with transaction.atomic():
                livro = Livro.objects.select_for_update().get(pk=form.cleaned_data['livro'].pk)
                if livro.quantidade_disponivel <= 0:
                    messages.error(request, f"Não há exemplares disponíveis de '{livro.titulo}'.")
                    return render(request, 'biblidoaluno/form_generico.html', {'form': form, 'titulo_pagina': 'Registrar Empréstimo'})

                emprestimo = form.save(commit=False)
                emprestimo.registrado_por = request.user
                emprestimo.save()

                livro.quantidade_disponivel -= 1
                livro.save(update_fields=['quantidade_disponivel'])

            nome_aluno = emprestimo.matricula.aluno.nome if emprestimo.matricula else "Aluno"
            messages.success(request, f"Empréstimo de '{livro.titulo}' registrado para {nome_aluno}!")
            return redirect('biblidoaluno:home')
        else:
            messages.error(request, "Não foi possível registrar o empréstimo. Verifique os erros abaixo.")
    else:
        form = EmprestimoForm(serie_id=serie_id)

    return render(request, 'biblidoaluno/form_generico.html', {'form': form, 'titulo_pagina': 'Registrar Empréstimo'})


@login_required
def devolver_livro(request, pk):
    emprestimo = get_object_or_404(Emprestimo, pk=pk)
    if request.method == 'POST' and not emprestimo.devolvido:
        with transaction.atomic():
            emprestimo.devolvido = True
            emprestimo.data_devolucao_real = timezone.localdate()
            emprestimo.save(update_fields=['devolvido', 'data_devolucao_real'])

            livro = Livro.objects.select_for_update().get(pk=emprestimo.livro.pk)
            if livro.quantidade_disponivel < livro.quantidade_total:
                livro.quantidade_disponivel += 1
                livro.save(update_fields=['quantidade_disponivel'])

        messages.success(request, f"Devolução de '{livro.titulo}' confirmada e estoque atualizado!")
    return redirect('biblidoaluno:home')