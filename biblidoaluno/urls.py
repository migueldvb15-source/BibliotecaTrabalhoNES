from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

app_name = 'biblidoaluno'

urlpatterns = [
    # 1. Página Inicial (Categorias + Busca Direta)
    path('', views.home_view, name='home'),

    # Navegação Hierárquica: Categoria -> Autor -> Saga/Livro
    path('categoria/<slug:nome_categoria>/', views.autores_por_categoria, name='autores_por_categoria'),
    path('categoria/<slug:nome_categoria>/autor/<slug:autor_slug>/', views.obras_por_autor, name='obras_por_autor'),
    
    # 3. Sagas e Livros (Detalhes e CRUD)
    path('sagas/<slug:slug>/', views.detalhe_saga, name='detalhe_saga'),
    path('livros/novo/', views.cadastrar_livro, name='cadastrar_livro'),
    path('livros/<slug:slug>/', views.detalhe_livro, name='detalhe_livro'),
    path('livros/<slug:slug>/editar/', views.editar_livro, name='editar_livro'),
    path('livros/<slug:slug>/excluir/', views.excluir_livro, name='excluir_livro'),
    path('autores/novo/', views.cadastrar_autor, name='cadastrar_autor'),

    # 4. Autenticação e Empréstimos
    path('cadastro/', views.cadastro_usuario, name='cadastro'),
    path('login/', auth_views.LoginView.as_view(template_name='biblidoaluno/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('emprestimos/novo/', views.registrar_emprestimo, name='registrar_emprestimo'),
    path('emprestimos/<int:pk>/devolver/', views.devolver_livro, name='devolver_livro'),
]