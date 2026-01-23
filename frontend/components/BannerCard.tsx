import React from 'react';
import { Download, Edit2, ArrowUpRight } from 'lucide-react';
interface BannerCardProps {
  title: string;
  style: 'Смелый' | 'Минималистичный';
  color: string;
  size?: 'large' | 'normal';
  onEdit?: () => void;
}
export function BannerCard({
  title,
  style,
  color,
  size = 'normal',
  onEdit
}: BannerCardProps) {
  return <div className={`group relative bg-zinc-900 border border-white/5 transition-all duration-300 hover:-translate-y-1 hover:border-white/20 ${size === 'large' ? 'md:col-span-2 md:row-span-2' : ''}`}>
      {/* Banner Preview Area */}
      <div className={`relative w-full ${size === 'large' ? 'h-80' : 'h-48'} ${color} p-8 flex flex-col justify-between overflow-hidden`}>
        <div className="absolute inset-0 bg-black/10 group-hover:bg-transparent transition-colors duration-500" />

        <div className="relative z-10 flex justify-between items-start">
          <span className="inline-flex items-center border border-black/10 px-3 py-1 text-[10px] font-bold uppercase tracking-widest text-black/70 bg-white/20 backdrop-blur-md">
            {style}
          </span>
        </div>

        <h3 className={`relative z-10 font-bold text-white drop-shadow-lg leading-none tracking-tight ${size === 'large' ? 'text-5xl' : 'text-3xl'}`}>
          {title}
        </h3>
      </div>

      {/* Card Actions */}
      <div className="flex items-center justify-between p-6 bg-zinc-900">
        <div className="flex gap-6">
          <button type="button" onClick={onEdit} className="flex items-center gap-2 text-xs font-bold uppercase tracking-widest text-zinc-500 hover:text-white transition-colors group/btn">
            <Edit2 className="h-3 w-3" />
            <span className="group-hover/btn:underline decoration-blue-600 underline-offset-4">
              Редактировать
            </span>
          </button>
          <button type="button" className="flex items-center gap-2 text-xs font-bold uppercase tracking-widest text-zinc-500 hover:text-white transition-colors group/btn">
            <Download className="h-3 w-3" />
            <span className="group-hover/btn:underline decoration-blue-600 underline-offset-4">
              Скачать
            </span>
          </button>
        </div>

        <ArrowUpRight className="h-5 w-5 text-zinc-700 group-hover:text-blue-600 transition-colors" />
      </div>
    </div>;
}