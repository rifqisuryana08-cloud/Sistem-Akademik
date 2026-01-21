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
    path('mahasiswa/<int:pk>/grade-history/', views.grade_history_view, name='grade_history'),

    # KRS
    path('krs/', views.KRSListView.as_view(), name='krs_list'),
    path('krs/add/', views.KRSCreateView.as_view(), name='krs_add'),
    path('krs/<int:pk>/', views.KRSDetailView.as_view(), name='krs_detail'),
    path('krs/<int:pk>/edit/', views.KRSUpdateView.as_view(), name='krs_edit'),
    path('krs/<int:pk>/submit/', views.krs_submit, name='krs_submit'),
    path('jadwal/', views.jadwal_list, name='jadwal_list'),
    path('grades/', views.grade_list, name='grade_list'),
    path('grades/<str:nim>/', views.grade_detail, name='grade_detail'),

    path('billing/', views.billing_list, name='billing_list'),
    path('billing/<int:pk>/', views.billing_detail, name='billing_detail'),

    path('attendance/qr/', views.attendance_qr_page, name='attendance_qr_page'),
    path('attendance/scan-ui/', views.attendance_scan_page, name='attendance_scan_page'),
    path('attendance/history/', views.attendance_history, name='attendance_history'),

    path('jadwal/recommend/', views.ScheduleRecommendView.as_view(), name='schedule_recommend'),

    # Payment webhook endpoint
    path('payments/webhook/', views.payment_webhook, name='payment_webhook'),

    # Attendance QR endpoint (staff-only)
    path('attendance/qr/<int:schedule_id>/', views.attendance_qr, name='attendance_qr'),

    # Attendance scan endpoint
    path('attendance/scan/', views.attendance_scan, name='attendance_scan'),
]
