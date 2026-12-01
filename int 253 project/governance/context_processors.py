from governance.models import EmergencyIncident, ComplianceViolation, MineSite

def governance_context(request):
    """
    Globally injects active emergency alerts and active violations into all templates.
    """
    active_emergencies = EmergencyIncident.objects.filter(status__in=['ACTIVE_EMERGENCY', 'EVACUATION_IN_PROGRESS'])
    active_violations_count = ComplianceViolation.objects.exclude(status='VERIFIED_CLOSED').count()
    critical_violations_count = ComplianceViolation.objects.filter(severity='CRITICAL_STOP_WORK').exclude(status='VERIFIED_CLOSED').count()
    all_mines = MineSite.objects.all()

    return {
        'global_active_emergencies': active_emergencies,
        'global_active_emergencies_count': active_emergencies.count(),
        'global_active_violations_count': active_violations_count,
        'global_critical_violations_count': critical_violations_count,
        'global_all_mines': all_mines,
    }

