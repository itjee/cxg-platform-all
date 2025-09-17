import { type ClassValue, clsx } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatDate(date: string | Date) {
  return new Intl.DateTimeFormat('ko-KR', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  }).format(new Date(date));
}

export function formatRole(role: string) {
  const roleMap: Record<string, string> = {
    SUPER_ADMIN: '최고 관리자',
    ADMIN: '관리자',
    SUPPORT: '지원팀',
    VIEWER: '뷰어',
  };
  return roleMap[role] || role;
}

export function formatStatus(status: string) {
  const statusMap: Record<string, string> = {
    ACTIVE: '활성',
    INACTIVE: '비활성',
    LOCKED: '잠김',
    SUSPENDED: '정지',
  };
  return statusMap[status] || status;
}