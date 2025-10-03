from supabase import create_client, Client
from datetime import datetime, timedelta
from typing import Optional, Dict, List
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import SUPABASE_URL, SUPABASE_KEY

class SupabaseDB:
    def __init__(self):
        self.client: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

    async def get_or_create_user(self, user_id: int, username: str = None,
                                  first_name: str = None, last_name: str = None) -> Dict:
        result = self.client.table("users").select("*").eq("id", user_id).limit(1).execute()

        if result.data and len(result.data) > 0:
            self.client.table("users").update({
                "last_active_at": datetime.utcnow().isoformat()
            }).eq("id", user_id).execute()
            return result.data[0]

        user_data = {
            "id": user_id,
            "username": username,
            "first_name": first_name,
            "last_name": last_name,
            "subscription_type": "free",
            "created_at": datetime.utcnow().isoformat(),
            "last_active_at": datetime.utcnow().isoformat()
        }

        result = self.client.table("users").insert(user_data).execute()
        return result.data[0]

    async def check_and_use_quota(self, user_id: int, model_type: str) -> bool:
        quota = await self.get_user_quota(user_id, model_type)

        if not quota:
            return False

        if quota["requests_used"] >= quota["requests_limit"]:
            return False

        self.client.table("request_quotas").update({
            "requests_used": quota["requests_used"] + 1
        }).eq("user_id", user_id).eq("model_type", model_type).execute()

        return True

    async def get_user_quota(self, user_id: int, model_type: str) -> Optional[Dict]:
        result = self.client.table("request_quotas").select("*").eq("user_id", user_id).eq("model_type", model_type).limit(1).execute()

        if result.data and len(result.data) > 0:
            return result.data[0]
        return None

    async def log_request(self, user_id: int, model_name: str, model_type: str,
                         prompt: str, response: str = None, file_url: str = None,
                         tokens_used: int = None, cost: float = None,
                         status: str = "completed", error_message: str = None):
        log_data = {
            "user_id": user_id,
            "model_name": model_name,
            "model_type": model_type,
            "prompt": prompt,
            "response": response,
            "file_url": file_url,
            "tokens_used": tokens_used,
            "cost": cost,
            "status": status,
            "error_message": error_message,
            "created_at": datetime.utcnow().isoformat()
        }

        self.client.table("request_history").insert(log_data).execute()

    async def create_support_ticket(self, user_id: int, subject: str, message: str) -> Dict:
        ticket_data = {
            "user_id": user_id,
            "subject": subject,
            "message": message,
            "status": "open",
            "priority": "medium"
        }

        result = self.client.table("support_tickets").insert(ticket_data).execute()
        return result.data[0]

    async def get_user_tickets(self, user_id: int) -> List[Dict]:
        result = self.client.table("support_tickets").select("*").eq("user_id", user_id).order("created_at", desc=True).execute()
        return result.data

    async def create_user_report(self, user_id: int, report_type: str, title: str, description: str) -> Dict:
        report_data = {
            "user_id": user_id,
            "report_type": report_type,
            "title": title,
            "description": description,
            "status": "pending"
        }

        result = self.client.table("user_reports").insert(report_data).execute()
        return result.data[0]

    async def get_user_reports(self, user_id: int) -> List[Dict]:
        result = self.client.table("user_reports").select("*").eq("user_id", user_id).order("created_at", desc=True).execute()
        return result.data

    async def get_user_stats(self, user_id: int) -> Dict:
        quotas = self.client.table("request_quotas").select("*").eq("user_id", user_id).execute()
        history_count = self.client.table("request_history").select("id", count="exact").eq("user_id", user_id).execute()

        return {
            "quotas": quotas.data,
            "total_requests": history_count.count if history_count.count else 0
        }

db = SupabaseDB()
