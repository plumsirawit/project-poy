"""Explicit interrupted hold with delivered alert, unavailable response."""
import json

routes = {
    'A_daily': ['daily_seat','transfer_to_commode','interrupted_use'],
    'A_commode': ['commode_seat','interrupted_use'],
    'B': ['daily_seat','configure_seat','interrupted_transition'],
    'C': ['daily_seat','prepare_collection','interrupted_collection'],
}

def results():
    return {route:dict(trace=path+['motion_inhibited','hold','alert_delivered','no_responder','hold'],
                       support='unverified',daily_seating_restored=False,reset_complete=False,
                       alert_delivered=True,responder_available=False)
            for route,path in routes.items()}

if __name__=='__main__':
    print(json.dumps(results(),indent=2))
