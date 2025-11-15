from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.HomeView.as_view(), name='home'),

    # Matakuliah CRUD
    path('matakuliah/', views.MatakuliahListView.as_view(), name='matakuliah_list'),
    path('matakuliah/add/', views.MatakuliahCreateView.as_view(), name='matakuliah_add'),
    path('matakuliah/<int:pk>/edit/', views.MatakuliahUpdateView.as_view(), name='matakuliah_edit'),
    path('matakuliah/<int:pk>/delete/', views.MatakuliahDeleteView.as_view(), name='matakuliah_delete'),

    # Mahasiswa CRUD
    path('mahasiswa/', views.MahasiswaListView.as_view(), name='mahasiswa_list'),
    path('mahasiswa/add/', views.MahasiswaCreateView.as_view(), name='mahasiswa_add'),
    path('mahasiswa/<int:pk>/edit/', views.MahasiswaUpdateView.as_view(), name='mahasiswa_edit'),
    path('mahasiswa/<int:pk>/delete/', views.MahasiswaDeleteView.as_view(), name='mahasiswa_delete'),

    # KRS
    path('krs/', views.KRSListView.as_view(), name='krs_list'),
    path('krs/add/', views.KRSCreateView.as_view(), name='krs_add'),
    path('krs/<int:pk>/', views.KRSDetailView.as_view(), name='krs_detail'),
    path('krs/<int:pk>/edit/', views.KRSUpdateView.as_view(), name='krs_edit'),
    path('krs/<int:pk>/submit/', views.krs_submit, name='krs_submit'),
]
