from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from .models import User, Admin, Dosen, Mahasiswa, Matakuliah


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
	fieldsets = DjangoUserAdmin.fieldsets + (
		('Role', {'fields': ('role',)}),
	)


@admin.register(Admin)
class AdminAdmin(admin.ModelAdmin):
	list_display = ('user', 'phone')


@admin.register(Dosen)
class DosenAdmin(admin.ModelAdmin):
	list_display = ('user', 'nidn', 'prodi')


@admin.register(Mahasiswa)
class MahasiswaAdmin(admin.ModelAdmin):
	list_display = ('user', 'nim', 'angkatan', 'prodi')


@admin.register(Matakuliah)
class MatakuliahAdmin(admin.ModelAdmin):
	list_display = ('kode', 'nama', 'sks', 'dosen')
