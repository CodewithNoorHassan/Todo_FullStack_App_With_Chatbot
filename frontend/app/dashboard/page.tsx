'use client';

import { TaskOverview } from '@/components/dashboard/task-overview';
import { DashboardLayout } from '@/components/dashboard/layout';
import FloatingChatButton from '@/components/chat/FloatingChatButton';
import { useAuth } from '@/lib/api/auth-context';

export default function DashboardPage() {
  const { user } = useAuth();

  return (
    <DashboardLayout>
      <div className="relative">
        <TaskOverview />
        {user && <FloatingChatButton userId={user.id} />}
      </div>
    </DashboardLayout>
  );
}
