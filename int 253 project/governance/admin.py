from django.contrib import admin
from governance.models import (
    UserProfile, MineSite, PitZone, ComplianceRegulation,
    IoTTelemetry, ComplianceViolation, AIVisionInspection,
    StatutoryAudit, EmergencyIncident, Worker, ESGEnvironmentalLog
)

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'badge_number', 'department', 'assigned_mine')
    list_filter = ('role', 'assigned_mine')
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'badge_number')


@admin.register(MineSite)
class MineSiteAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'subsidiary', 'mine_type', 'state', 'status', 'approved_depth_meters')
    list_filter = ('mine_type', 'status', 'state')
    search_fields = ('name', 'code', 'subsidiary')


@admin.register(PitZone)
class PitZoneAdmin(admin.ModelAdmin):
    list_display = ('name', 'zone_code', 'mine', 'zone_category', 'depth_meters', 'current_safety_status', 'last_hazard_index')
    list_filter = ('zone_category', 'current_safety_status', 'mine')
    search_fields = ('name', 'zone_code')


@admin.register(ComplianceRegulation)
class ComplianceRegulationAdmin(admin.ModelAdmin):
    list_display = ('reg_code', 'title', 'statutory_body', 'compliance_area', 'statutory_penalty_amount', 'stop_work_mandate')
    list_filter = ('statutory_body', 'compliance_area', 'stop_work_mandate')
    search_fields = ('reg_code', 'title', 'standard_description')


@admin.register(IoTTelemetry)
class IoTTelemetryAdmin(admin.ModelAdmin):
    list_display = ('pit_zone', 'timestamp', 'methane_ch4', 'carbon_monoxide_co', 'oxygen_o2', 'air_velocity_mps', 'ai_hazard_score', 'ai_hazard_level', 'is_anomaly')
    list_filter = ('ai_hazard_level', 'is_anomaly', 'pit_zone__mine')
    search_fields = ('pit_zone__name', 'anomaly_reasons')
    readonly_fields = ('timestamp',)


@admin.register(ComplianceViolation)
class ComplianceViolationAdmin(admin.ModelAdmin):
    list_display = ('violation_id', 'title', 'mine', 'pit_zone', 'severity', 'status', 'fine_imposed', 'reported_at')
    list_filter = ('severity', 'status', 'detected_source', 'mine')
    search_fields = ('violation_id', 'title', 'description')


@admin.register(AIVisionInspection)
class AIVisionInspectionAdmin(admin.ModelAdmin):
    list_display = ('inspection_id', 'mine', 'pit_zone', 'inspection_type', 'persons_detected', 'violations_count', 'compliance_passed', 'ai_confidence_pct')
    list_filter = ('compliance_passed', 'inspection_type', 'mine')
    search_fields = ('inspection_id',)


@admin.register(StatutoryAudit)
class StatutoryAuditAdmin(admin.ModelAdmin):
    list_display = ('audit_id', 'mine', 'auditing_agency', 'lead_auditor_name', 'overall_governance_score', 'grade_rating', 'status')
    list_filter = ('auditing_agency', 'grade_rating', 'status', 'mine')
    search_fields = ('audit_id', 'lead_auditor_name')


@admin.register(EmergencyIncident)
class EmergencyIncidentAdmin(admin.ModelAdmin):
    list_display = ('incident_code', 'mine', 'pit_zone', 'incident_type', 'severity', 'status', 'triggered_at', 'alarm_siren_triggered')
    list_filter = ('severity', 'status', 'incident_type', 'mine')
    search_fields = ('incident_code', 'incident_log')


@admin.register(Worker)
class WorkerAdmin(admin.ModelAdmin):
    list_display = ('employee_id', 'full_name', 'designation', 'mine', 'assigned_zone', 'pme_status', 'is_underground_now')
    list_filter = ('designation', 'pme_status', 'is_underground_now', 'mine')
    search_fields = ('employee_id', 'full_name')


@admin.register(ESGEnvironmentalLog)
class ESGEnvironmentalLogAdmin(admin.ModelAdmin):
    list_display = ('mine', 'report_period', 'carbon_ghg_emissions_mt', 'water_treated_pct', 'discharge_water_ph', 'reclamation_compliance_pct')
    list_filter = ('mine',)
    search_fields = ('mine__name', 'report_period')
