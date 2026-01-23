import React, { useState } from 'react';
import { Wand2 } from 'lucide-react';
type Page = 'generator' | 'gallery';
type Language = 'EN' | 'RU';
interface NavigationProps {
  activePage: Page;
  onNavigate: (page: Page) => void;
}
export function Navigation({
  activePage,
  onNavigate
}: NavigationProps) {
  const [language, setLanguage] = useState<Language>('RU');
  const toggleLanguage = () => {
    setLanguage(prev => prev === 'EN' ? 'RU' : 'EN');
  };
  return <nav className="fixed top-0 z-50 w-full bg-black/50 backdrop-blur-xl border-b border-white/5">
      <div className="mx-auto flex h-20 max-w-[1400px] items-center justify-between px-6 lg:px-12">
        <div className="flex items-center gap-12">
          {/* Logo */}
          <button type="button" onClick={() => onNavigate('generator')} className="group flex items-center gap-3 text-xl font-bold tracking-tight text-white transition-opacity hover:opacity-80">
            <div className="flex h-8 w-8 items-center justify-center bg-white text-black rounded-sm">
              <Wand2 className="h-5 w-5" />
            </div>
            <span className="font-mono tracking-tighter">BANNERGEN</span>
          </button>

          {/* Desktop Nav Links */}
          <div className="hidden md:flex md:gap-8">
            <button type="button" onClick={() => onNavigate('generator')} className={`text-xs font-bold uppercase tracking-widest transition-colors ${activePage === 'generator' ? 'text-white' : 'text-zinc-500 hover:text-white'}`}>
              Генератор
            </button>
            <button type="button" onClick={() => onNavigate('gallery')} className={`text-xs font-bold uppercase tracking-widest transition-colors ${activePage === 'gallery' ? 'text-white' : 'text-zinc-500 hover:text-white'}`}>
              Галерея
            </button>
          </div>
        </div>

        {/* Compact Language Switcher - Shows current language only */}
        <button type="button" onClick={toggleLanguage} className="px-4 py-2 bg-zinc-900 border border-zinc-800 rounded-sm text-xs font-bold uppercase tracking-widest text-white hover:bg-zinc-800 hover:border-zinc-700 transition-all">
          {language}
        </button>
      </div>
    </nav>;
}