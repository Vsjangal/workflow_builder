from django.urls import path
from . import views

urlpatterns = [
    path('executions/', views.list_executions, name='list_executions'),
    path('executions/<str:execution_id>/', views.get_execution, name='get_execution'),
    path('executions/<str:execution_id>/delete/', views.delete_execution, name='delete_execution'),
    path('demo/run/', views.run_demo, name='run_demo'),
]

