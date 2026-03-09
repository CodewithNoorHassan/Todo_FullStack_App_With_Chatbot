import React from 'react';
import { Avatar, AvatarFallback, AvatarImage } from '@/components/ui/avatar';
import { Bot, User } from 'lucide-react';

interface CustomAvatarProps {
  src?: string;
  alt: string;
  role: 'user' | 'assistant';
  className?: string;
}

const CustomAvatar: React.FC<CustomAvatarProps> = ({ src, alt, role, className = '' }) => {
  const bgColor = role === 'user' 
    ? 'bg-gradient-to-br from-slate-600 to-slate-700' 
    : 'bg-gradient-to-br from-blue-500 to-indigo-500';
  
  const fallbackIcon = role === 'user' ? <User className="h-4 w-4" /> : <Bot className="h-4 w-4" />;
  
  return (
    <Avatar className={`h-9 w-9 flex-shrink-0 ${className}`}>
      <AvatarImage 
        src={src} 
        alt={alt} 
        onError={(e) => {
          const target = e.target as HTMLImageElement;
          target.src = `https://api.dicebear.com/7.x/bottts-neutral/svg?seed=${encodeURIComponent(alt)}&backgroundColor=b6e3f4,c0e3ff,ffd5dc,ffd5cc&radius=50`;
        }}
      />
      <AvatarFallback className={`${bgColor} text-white flex items-center justify-center`}>
        {fallbackIcon}
      </AvatarFallback>
    </Avatar>
  );
};

export default CustomAvatar;