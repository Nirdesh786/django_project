from django.urls import path
from governance import views

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('mine/<int:mine_id>/', views.mine_detail_view, name='mine_detail'),
    path('telemetry/', views.telemetry_live_view, name='telemetry_live'),
    path('api/telemetry/latest/', views.api_telemetry_latest, name='api_telemetry_latest'),
    path('ai-predict/', views.ai_predict_view, name='ai_predict'),
    path('ai-vision/', views.ai_vision_inspection_view, name='ai_vision_inspection'),
    path('violations/', views.compliance_violations_view, name='compliance_violations'),
    path('audits/', views.statutory_audits_view, name='statutory_audits'),
    path('audits/<str:audit_id>/pdf/', views.download_audit_pdf_view, name='download_audit_pdf'),
    path('emergencies/', views.emergency_incident_view, name='emergency_incidents'),
    path('emergencies/<str:incident_code>/form-iv/', views.download_incident_form_iv_view, name='download_incident_form_iv'),
    path('export/telemetry/csv/', views.export_telemetry_csv_view, name='export_telemetry_csv'),
    path('export/violations/csv/', views.export_violations_csv_view, name='export_violations_csv'),
    path('mine-map/', views.mine_map_view, name='mine_map'),
    path('api/copilot/', views.api_copilot_query, name='api_copilot_query'),
    path('workers/', views.worker_roster_view, name='worker_roster'),
    path('esg/', views.esg_dashboard_view, name='esg_dashboard'),
    path('seed-demo/', views.seed_demo_view, name='seed_demo'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
]

