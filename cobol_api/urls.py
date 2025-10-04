from django.urls import path
from . import views

urlpatterns = [
    path('cobol/files/', views.ListCobolFilesView.as_view(), name='list_cobol_files'),
    path('cobol/compile/', views.CompileCobolView.as_view(), name='compile_cobol'),
    path('cobol/execute/', views.ExecuteCobolView.as_view(), name='execute_cobol'),
    path('cobol/compile-and-run/', views.CompileAndRunCobolView.as_view(), name='compile_and_run_cobol'),
]