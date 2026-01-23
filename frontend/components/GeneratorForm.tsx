import React, { useState } from 'react';
import { Sparkles, ChevronDown, ArrowRight } from 'lucide-react';
export function GeneratorForm() {
  const [description, setDescription] = useState('');
  const [isGenerating, setIsGenerating] = useState(false);
  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setIsGenerating(true);
    setTimeout(() => setIsGenerating(false), 2000);
  };
  return <div className="bg-zinc-900/50 p-8 md:p-12 border border-white/5 backdrop-blur-sm">
      <form onSubmit={handleSubmit} className="space-y-12">
        {/* Description Field */}
        <div className="space-y-4">
          <div className="flex justify-between items-baseline">
            <label htmlFor="description" className="text-xs font-bold uppercase tracking-widest text-zinc-500">
              Описание баннера
            </label>
            <span className="text-xs font-mono text-zinc-600">
              {description.length} / 1000
            </span>
          </div>

          <div className="relative group">
            <textarea id="description" rows={4} className="block w-full bg-black border border-zinc-800 p-6 text-lg text-white placeholder:text-zinc-700 focus:border-blue-600 focus:ring-0 focus:outline-none transition-colors resize-none rounded-sm" placeholder="Опишите ваш баннер..." value={description} onChange={e => setDescription(e.target.value)} maxLength={1000} />
          </div>

          <div className="flex flex-wrap gap-3 text-xs">
            <span className="text-zinc-600 uppercase tracking-wider font-bold">
              Примеры:
            </span>
            <button type="button" onClick={() => setDescription('Tech conference 2025')} className="text-zinc-400 hover:text-blue-500 transition-colors border-b border-zinc-800 hover:border-blue-500 pb-0.5">
              Tech conference 2025
            </button>
            <button type="button" onClick={() => setDescription('Organic skincare launch')} className="text-zinc-400 hover:text-blue-500 transition-colors border-b border-zinc-800 hover:border-blue-500 pb-0.5">
              Organic skincare launch
            </button>
          </div>
        </div>

        {/* Options Grid */}
        <div className="grid gap-8 sm:grid-cols-2">
          <div className="space-y-4">
            <label htmlFor="style" className="text-xs font-bold uppercase tracking-widest text-zinc-500">
              Стиль
            </label>
            <div className="relative">
              <select id="style" className="block w-full appearance-none bg-black border border-zinc-800 py-4 pl-6 pr-12 text-white focus:border-blue-600 focus:outline-none rounded-sm cursor-pointer hover:border-zinc-700 transition-colors">
                <option>Минималистичный</option>
                <option>Смелый</option>
                <option>Корпоративный</option>
                <option>Игровой</option>
              </select>
              <ChevronDown className="pointer-events-none absolute right-4 top-1/2 -translate-y-1/2 h-4 w-4 text-zinc-500" />
            </div>
          </div>

          <div className="space-y-4">
            <label htmlFor="variants" className="text-xs font-bold uppercase tracking-widest text-zinc-500">
              Варианты
            </label>
            <div className="relative">
              <select id="variants" className="block w-full appearance-none bg-black border border-zinc-800 py-4 pl-6 pr-12 text-white focus:border-blue-600 focus:outline-none rounded-sm cursor-pointer hover:border-zinc-700 transition-colors">
                <option>3 варианта</option>
                <option>1 вариант</option>
                <option>5 вариантов</option>
              </select>
              <ChevronDown className="pointer-events-none absolute right-4 top-1/2 -translate-y-1/2 h-4 w-4 text-zinc-500" />
            </div>
          </div>
        </div>

        {/* Submit Button */}
        <button type="submit" disabled={isGenerating || description.length < 10} className="group relative flex w-full items-center justify-center gap-4 bg-blue-600 px-8 py-6 text-sm font-bold uppercase tracking-widest text-white transition-all hover:bg-blue-500 disabled:cursor-not-allowed disabled:opacity-50 disabled:hover:bg-blue-600 rounded-sm">
          {isGenerating ? <>
              <div className="h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent" />
              <span>Генерируем...</span>
            </> : <>
              <span>Генерировать</span>
              <ArrowRight className="h-4 w-4 transition-transform group-hover:translate-x-1" />
            </>}
        </button>
      </form>
    </div>;
}