import React, { useCallback, useState, Component } from 'react';
import { AlignCenter, AlignLeft, AlignRight, ArrowLeft, ChevronDown, ChevronUp, Download, Eye, EyeOff, Grid, Layers, Layout, Maximize, Palette, Plus, Redo, RotateCcw, Trash2, Type, Undo } from 'lucide-react';
interface EditorPageProps {
  onBack: () => void;
  initialTitle?: string;
  initialColor?: string;
}
type LayerType = {
  id: string;
  text: string;
  fontSize: number;
  fontFamily: string;
  fontWeight: string;
  textAlign: 'left' | 'center' | 'right';
  color: string;
  opacity: number;
  letterSpacing: number;
  lineHeight: number;
  uppercase: boolean;
  shadow: boolean;
  visible: boolean;
  y: number;
};
type BackgroundType = {
  type: 'solid' | 'gradient' | 'pattern';
  color1: string;
  color2: string;
  angle: number;
  pattern: 'none' | 'dots' | 'grid' | 'lines';
};
type HistoryState = {
  layers: LayerType[];
  background: BackgroundType;
};
interface SectionHeaderProps {
  id: string;
  title: string;
  icon: ComponentType<{
    className?: string;
  }>;
}
const FONTS = ['Inter', 'Roboto', 'Playfair Display', 'Montserrat', 'Space Grotesk'];
const WEIGHTS = ['300', '400', '500', '700', '900'];
const PATTERNS = ['none', 'dots', 'grid', 'lines'] as const;
const COLOR_MAP: Record<string, string> = {
  'blue-600': '#2563eb',
  'red-600': '#dc2626',
  'emerald-600': '#059669',
  'orange-600': '#ea580c',
  'purple-600': '#9333ea',
  'indigo-600': '#4f46e5',
  'rose-600': '#e11d48',
  'zinc-900': '#18181b',
  black: '#000000'
};
const COLOR_OPTIONS = [{
  name: 'Синий',
  value: 'blue-600',
  hex: '#2563eb'
}, {
  name: 'Красный',
  value: 'red-600',
  hex: '#dc2626'
}, {
  name: 'Зелёный',
  value: 'emerald-600',
  hex: '#059669'
}, {
  name: 'Оранжевый',
  value: 'orange-600',
  hex: '#ea580c'
}, {
  name: 'Фиолетовый',
  value: 'purple-600',
  hex: '#9333ea'
}, {
  name: 'Индиго',
  value: 'indigo-600',
  hex: '#4f46e5'
}, {
  name: 'Розовый',
  value: 'rose-600',
  hex: '#e11d48'
}, {
  name: 'Серый',
  value: 'zinc-900',
  hex: '#18181b'
}, {
  name: 'Чёрный',
  value: 'black',
  hex: '#000000'
}];
export function EditorPage({
  onBack,
  initialTitle = 'Your Banner',
  initialColor = 'bg-blue-600'
}: EditorPageProps) {
  const [layers, setLayers] = useState<LayerType[]>([{
    id: '1',
    text: initialTitle,
    fontSize: 64,
    fontFamily: 'Inter',
    fontWeight: '900',
    textAlign: 'left',
    color: '#ffffff',
    opacity: 100,
    letterSpacing: -0.05,
    lineHeight: 1.1,
    uppercase: false,
    shadow: true,
    visible: true,
    y: 40
  }, {
    id: '2',
    text: 'Subtitle text here',
    fontSize: 24,
    fontFamily: 'Inter',
    fontWeight: '400',
    textAlign: 'left',
    color: '#cccccc',
    opacity: 80,
    letterSpacing: 0,
    lineHeight: 1.5,
    uppercase: false,
    shadow: false,
    visible: true,
    y: 60
  }]);
  const [activeLayerId, setActiveLayerId] = useState<string>('1');
  const [background, setBackground] = useState<BackgroundType>({
    type: 'solid',
    color1: initialColor.replace('bg-', ''),
    color2: 'purple-600',
    angle: 45,
    pattern: 'none'
  });
  const [expandedSection, setExpandedSection] = useState<string>('typography');
  const [history, setHistory] = useState<HistoryState[]>([]);
  const [historyIndex, setHistoryIndex] = useState(-1);
  const activeLayer = layers.find(l => l.id === activeLayerId) || layers[0];
  const updateLayer = useCallback((id: string, updates: Partial<LayerType>) => {
    setLayers(prevLayers => {
      const newLayers = prevLayers.map(l => l.id === id ? {
        ...l,
        ...updates
      } : l);
      return newLayers;
    });
  }, []);
  const addToHistory = useCallback((state: HistoryState) => {
    setHistory(prev => {
      const newHistory = prev.slice(0, historyIndex + 1);
      newHistory.push(state);
      if (newHistory.length > 20) newHistory.shift();
      return newHistory;
    });
    setHistoryIndex(prev => prev + 1);
  }, [historyIndex]);
  const handleUndo = useCallback(() => {
    if (historyIndex > 0) {
      const prevState = history[historyIndex - 1];
      setLayers(prevState.layers);
      setBackground(prevState.background);
      setHistoryIndex(historyIndex - 1);
    }
  }, [history, historyIndex]);
  const handleRedo = useCallback(() => {
    if (historyIndex < history.length - 1) {
      const nextState = history[historyIndex + 1];
      setLayers(nextState.layers);
      setBackground(nextState.background);
      setHistoryIndex(historyIndex + 1);
    }
  }, [history, historyIndex]);
  const addLayer = useCallback(() => {
    const newLayer: LayerType = {
      id: Date.now().toString(),
      text: 'New Text Layer',
      fontSize: 32,
      fontFamily: 'Inter',
      fontWeight: '500',
      textAlign: 'center',
      color: '#ffffff',
      opacity: 100,
      letterSpacing: 0,
      lineHeight: 1.2,
      uppercase: false,
      shadow: false,
      visible: true,
      y: 50
    };
    setLayers(prev => [...prev, newLayer]);
    setActiveLayerId(newLayer.id);
  }, []);
  const deleteLayer = useCallback((id: string) => {
    if (layers.length <= 1) return;
    setLayers(prev => {
      const newLayers = prev.filter(l => l.id !== id);
      if (activeLayerId === id) {
        setActiveLayerId(newLayers[0].id);
      }
      return newLayers;
    });
  }, [layers.length, activeLayerId]);
  const getBackgroundStyle = () => {
    const c1 = COLOR_MAP[background.color1] || background.color1;
    const c2 = COLOR_MAP[background.color2] || background.color2;
    if (background.type === 'solid') {
      return {
        backgroundColor: c1
      };
    }
    if (background.type === 'gradient') {
      return {
        background: `linear-gradient(${background.angle}deg, ${c1}, ${c2})`
      };
    }
    return {
      backgroundColor: c1
    };
  };
  const getPatternStyle = () => {
    if (background.pattern === 'dots') {
      return {
        backgroundImage: 'radial-gradient(circle, rgba(255,255,255,0.1) 1px, transparent 1px)',
        backgroundSize: '20px 20px'
      };
    }
    if (background.pattern === 'grid') {
      return {
        backgroundImage: 'linear-gradient(rgba(255,255,255,0.05) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.05) 1px, transparent 1px)',
        backgroundSize: '20px 20px'
      };
    }
    if (background.pattern === 'lines') {
      return {
        backgroundImage: 'repeating-linear-gradient(45deg, transparent, transparent 10px, rgba(255,255,255,0.05) 10px, rgba(255,255,255,0.05) 20px)'
      };
    }
    return {};
  };
  const SectionHeader = ({
    id,
    title,
    icon: Icon
  }: SectionHeaderProps) => <button type="button" onClick={() => setExpandedSection(expandedSection === id ? '' : id)} className={`w-full flex items-center justify-between p-4 bg-zinc-900 border-b border-white/5 transition-colors ${expandedSection === id ? 'text-blue-500' : 'text-white hover:bg-zinc-800'}`}>
      <div className="flex items-center gap-3">
        <Icon className="h-4 w-4" />
        <span className="text-xs font-bold uppercase tracking-widest">
          {title}
        </span>
      </div>
      {expandedSection === id ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
    </button>;
  return <div className="min-h-screen pt-20 bg-black text-white">
      <div className="mx-auto max-w-[1800px] px-6 py-8 h-[calc(100vh-5rem)] flex flex-col">
        <div className="flex items-center justify-between mb-6 pb-6 border-b border-white/10">
          <div className="flex items-center gap-6">
            <button type="button" onClick={onBack} className="flex items-center gap-2 text-xs font-bold uppercase tracking-widest text-zinc-500 hover:text-white transition-colors">
              <ArrowLeft className="h-4 w-4" /> Назад
            </button>
            <div className="h-6 w-px bg-zinc-800" />
            <div className="flex gap-2">
              <button type="button" onClick={handleUndo} disabled={historyIndex <= 0} className="p-2 text-zinc-400 hover:text-white disabled:opacity-30 transition-colors" title="Undo">
                <Undo className="h-4 w-4" />
              </button>
              <button type="button" onClick={handleRedo} disabled={historyIndex >= history.length - 1} className="p-2 text-zinc-400 hover:text-white disabled:opacity-30 transition-colors" title="Redo">
                <Redo className="h-4 w-4" />
              </button>
              <button type="button" onClick={() => window.location.reload()} className="p-2 text-zinc-400 hover:text-white transition-colors" title="Reset">
                <RotateCcw className="h-4 w-4" />
              </button>
            </div>
          </div>

          <div className="flex items-center gap-4">
            <div className="flex items-center gap-2 bg-zinc-900 p-1 rounded-sm border border-zinc-800">
              <button type="button" className="px-3 py-1.5 text-[10px] font-bold uppercase tracking-widest bg-zinc-800 text-white rounded-sm">
                1200×600
              </button>
              <button type="button" className="px-3 py-1.5 text-[10px] font-bold uppercase tracking-widest text-zinc-500 hover:text-white transition-colors">
                Square
              </button>
              <button type="button" className="px-3 py-1.5 text-[10px] font-bold uppercase tracking-widest text-zinc-500 hover:text-white transition-colors">
                Story
              </button>
            </div>
            <button type="button" className="flex items-center gap-2 bg-blue-600 hover:bg-blue-500 px-6 py-2.5 text-xs font-bold uppercase tracking-widest text-white transition-colors rounded-sm">
              <Download className="h-4 w-4" /> Экспорт
            </button>
          </div>
        </div>

        <div className="flex-1 grid grid-cols-12 gap-8 min-h-0">
          <div className="col-span-8 flex flex-col bg-zinc-900/30 border border-white/5 rounded-sm relative overflow-hidden">
            <div className="absolute top-4 left-4 z-10 flex gap-2">
              <button type="button" className="p-2 bg-black/50 backdrop-blur text-white hover:bg-blue-600 transition-colors rounded-sm border border-white/10">
                <Maximize className="h-4 w-4" />
              </button>
              <button type="button" className="p-2 bg-black/50 backdrop-blur text-white hover:bg-blue-600 transition-colors rounded-sm border border-white/10">
                <Grid className="h-4 w-4" />
              </button>
            </div>

            <div className="flex-1 flex items-center justify-center p-12 overflow-auto">
              <div className="relative w-[1200px] h-[600px] shadow-2xl transition-all duration-300 origin-center scale-[0.6] lg:scale-[0.7] xl:scale-[0.8]" style={{
              ...getBackgroundStyle(),
              ...getPatternStyle()
            }}>
                {layers.map(layer => layer.visible && <div key={layer.id} className={`absolute w-full px-12 transition-all duration-200 cursor-move ${activeLayerId === layer.id ? 'ring-2 ring-blue-500 ring-offset-2 ring-offset-black/50 z-10' : 'hover:ring-1 hover:ring-white/20'}`} style={{
                top: `${layer.y}%`,
                transform: 'translateY(-50%)',
                textAlign: layer.textAlign
              }} onClick={e => {
                e.stopPropagation();
                setActiveLayerId(layer.id);
              }}>
                        <p style={{
                  fontSize: `${layer.fontSize}px`,
                  fontFamily: layer.fontFamily,
                  fontWeight: layer.fontWeight,
                  color: layer.color,
                  opacity: layer.opacity / 100,
                  letterSpacing: `${layer.letterSpacing}em`,
                  lineHeight: layer.lineHeight,
                  textTransform: layer.uppercase ? 'uppercase' : 'none',
                  textShadow: layer.shadow ? '0 4px 12px rgba(0,0,0,0.5)' : 'none'
                }}>
                          {layer.text}
                        </p>
                      </div>)}
              </div>
            </div>
          </div>

          <div className="col-span-4 flex flex-col bg-zinc-900 border border-white/5 rounded-sm overflow-hidden h-full">
            <div className="flex-1 overflow-y-auto">
              <div className="border-b border-white/5">
                <SectionHeader id="layers" title="Слои" icon={Layers} />
                {expandedSection === 'layers' && <div className="p-4 space-y-2 bg-black/20">
                    {layers.map((layer, index) => <div key={layer.id} className={`flex items-center gap-3 p-3 rounded-sm border transition-colors cursor-pointer ${activeLayerId === layer.id ? 'bg-blue-600/10 border-blue-600' : 'bg-zinc-900 border-zinc-800 hover:border-zinc-700'}`} onClick={() => setActiveLayerId(layer.id)}>
                        <span className="text-xs font-mono text-zinc-500 w-4">
                          {index + 1}
                        </span>
                        <span className="text-sm font-medium text-white flex-1 truncate">
                          {layer.text}
                        </span>
                        <div className="flex items-center gap-1">
                          <button type="button" onClick={e => {
                      e.stopPropagation();
                      updateLayer(layer.id, {
                        visible: !layer.visible
                      });
                    }} className={`p-1.5 rounded-sm hover:bg-white/10 ${layer.visible ? 'text-zinc-400' : 'text-zinc-700'}`}>
                            {layer.visible ? <Eye className="h-3 w-3" /> : <EyeOff className="h-3 w-3" />}
                          </button>
                          <button type="button" onClick={e => {
                      e.stopPropagation();
                      deleteLayer(layer.id);
                    }} className="p-1.5 rounded-sm hover:bg-red-500/20 text-zinc-400 hover:text-red-500">
                            <Trash2 className="h-3 w-3" />
                          </button>
                        </div>
                      </div>)}
                    <button type="button" onClick={addLayer} className="w-full py-3 flex items-center justify-center gap-2 border border-dashed border-zinc-700 text-zinc-500 hover:text-white hover:border-zinc-500 hover:bg-white/5 transition-colors rounded-sm text-xs font-bold uppercase tracking-wider">
                      <Plus className="h-3 w-3" /> Добавить слой
                    </button>
                  </div>}
              </div>

              <div className="border-b border-white/5">
                <SectionHeader id="typography" title="Типографика" icon={Type} />
                {expandedSection === 'typography' && <div className="p-6 space-y-6 bg-black/20">
                    <div className="space-y-2">
                      <label htmlFor="layer-text" className="text-[10px] font-bold uppercase tracking-widest text-zinc-500">
                        Текст
                      </label>
                      <textarea id="layer-text" value={activeLayer.text} onChange={e => updateLayer(activeLayer.id, {
                    text: e.target.value
                  })} className="w-full bg-black border border-zinc-800 p-3 text-white focus:border-blue-600 focus:outline-none rounded-sm resize-none h-24 text-sm" />
                    </div>

                    <div className="grid grid-cols-2 gap-4">
                      <div className="space-y-2">
                        <label htmlFor="font-family" className="text-[10px] font-bold uppercase tracking-widest text-zinc-500">
                          Шрифт
                        </label>
                        <select id="font-family" value={activeLayer.fontFamily} onChange={e => updateLayer(activeLayer.id, {
                      fontFamily: e.target.value
                    })} className="w-full bg-black border border-zinc-800 p-2 text-white text-sm focus:border-blue-600 focus:outline-none rounded-sm">
                          {FONTS.map(f => <option key={f} value={f}>
                              {f}
                            </option>)}
                        </select>
                      </div>
                      <div className="space-y-2">
                        <label htmlFor="font-weight" className="text-[10px] font-bold uppercase tracking-widest text-zinc-500">
                          Начертание
                        </label>
                        <select id="font-weight" value={activeLayer.fontWeight} onChange={e => updateLayer(activeLayer.id, {
                      fontWeight: e.target.value
                    })} className="w-full bg-black border border-zinc-800 p-2 text-white text-sm focus:border-blue-600 focus:outline-none rounded-sm">
                          {WEIGHTS.map(w => <option key={w} value={w}>
                              {w}
                            </option>)}
                        </select>
                      </div>
                    </div>

                    <div className="space-y-4">
                      <div className="flex justify-between items-center">
                        <label className="text-[10px] font-bold uppercase tracking-widest text-zinc-500">
                          Размер: {activeLayer.fontSize}px
                        </label>
                        <input type="range" min="12" max="200" value={activeLayer.fontSize} onChange={e => updateLayer(activeLayer.id, {
                      fontSize: Number(e.target.value)
                    })} className="w-32 accent-blue-600" />
                      </div>
                      <div className="flex justify-between items-center">
                        <label className="text-[10px] font-bold uppercase tracking-widest text-zinc-500">
                          Интервал: {activeLayer.letterSpacing.toFixed(2)}em
                        </label>
                        <input type="range" min="-0.1" max="0.5" step="0.01" value={activeLayer.letterSpacing} onChange={e => updateLayer(activeLayer.id, {
                      letterSpacing: Number(e.target.value)
                    })} className="w-32 accent-blue-600" />
                      </div>
                      <div className="flex justify-between items-center">
                        <label className="text-[10px] font-bold uppercase tracking-widest text-zinc-500">
                          Высота строки: {activeLayer.lineHeight.toFixed(1)}
                        </label>
                        <input type="range" min="0.8" max="2.5" step="0.1" value={activeLayer.lineHeight} onChange={e => updateLayer(activeLayer.id, {
                      lineHeight: Number(e.target.value)
                    })} className="w-32 accent-blue-600" />
                      </div>
                    </div>

                    <div className="flex gap-2">
                      <button type="button" onClick={() => updateLayer(activeLayer.id, {
                    textAlign: 'left'
                  })} className={`flex-1 p-2 border rounded-sm transition-colors ${activeLayer.textAlign === 'left' ? 'border-blue-600 bg-blue-600/10 text-blue-600' : 'border-zinc-800 text-zinc-500 hover:border-zinc-700'}`}>
                        <AlignLeft className="h-4 w-4 mx-auto" />
                      </button>
                      <button type="button" onClick={() => updateLayer(activeLayer.id, {
                    textAlign: 'center'
                  })} className={`flex-1 p-2 border rounded-sm transition-colors ${activeLayer.textAlign === 'center' ? 'border-blue-600 bg-blue-600/10 text-blue-600' : 'border-zinc-800 text-zinc-500 hover:border-zinc-700'}`}>
                        <AlignCenter className="h-4 w-4 mx-auto" />
                      </button>
                      <button type="button" onClick={() => updateLayer(activeLayer.id, {
                    textAlign: 'right'
                  })} className={`flex-1 p-2 border rounded-sm transition-colors ${activeLayer.textAlign === 'right' ? 'border-blue-600 bg-blue-600/10 text-blue-600' : 'border-zinc-800 text-zinc-500 hover:border-zinc-700'}`}>
                        <AlignRight className="h-4 w-4 mx-auto" />
                      </button>
                    </div>

                    <div className="flex gap-2">
                      <button type="button" onClick={() => updateLayer(activeLayer.id, {
                    uppercase: !activeLayer.uppercase
                  })} className={`flex-1 p-2 border rounded-sm transition-colors ${activeLayer.uppercase ? 'border-blue-600 bg-blue-600/10 text-blue-600' : 'border-zinc-800 text-zinc-500 hover:border-zinc-700'}`}>
                        <span className="text-xs font-bold">AA</span>
                      </button>
                      <button type="button" onClick={() => updateLayer(activeLayer.id, {
                    shadow: !activeLayer.shadow
                  })} className={`flex-1 p-2 border rounded-sm transition-colors ${activeLayer.shadow ? 'border-blue-600 bg-blue-600/10 text-blue-600' : 'border-zinc-800 text-zinc-500 hover:border-zinc-700'}`}>
                        <span className="text-xs font-bold">Shadow</span>
                      </button>
                    </div>
                  </div>}
              </div>

              <div className="border-b border-white/5">
                <SectionHeader id="background" title="Фон" icon={Palette} />
                {expandedSection === 'background' && <div className="p-6 space-y-6 bg-black/20">
                    <div className="flex gap-2 mb-4">
                      <button type="button" onClick={() => setBackground({
                    ...background,
                    type: 'solid'
                  })} className={`flex-1 py-2 text-xs font-bold uppercase tracking-wider border rounded-sm ${background.type === 'solid' ? 'border-blue-600 bg-blue-600 text-white' : 'border-zinc-800 text-zinc-500 hover:border-zinc-600'}`}>
                        Solid
                      </button>
                      <button type="button" onClick={() => setBackground({
                    ...background,
                    type: 'gradient'
                  })} className={`flex-1 py-2 text-xs font-bold uppercase tracking-wider border rounded-sm ${background.type === 'gradient' ? 'border-blue-600 bg-blue-600 text-white' : 'border-zinc-800 text-zinc-500 hover:border-zinc-600'}`}>
                        Gradient
                      </button>
                    </div>

                    <div className="space-y-2">
                      <label className="text-[10px] font-bold uppercase tracking-widest text-zinc-500">
                        Основной цвет
                      </label>
                      <div className="grid grid-cols-5 gap-2">
                        {COLOR_OPTIONS.map(color => <button type="button" key={color.value} onClick={() => setBackground({
                      ...background,
                      color1: color.value
                    })} className={`aspect-square rounded-sm border-2 transition-all ${background.color1 === color.value ? 'border-white scale-110' : 'border-zinc-800 hover:border-zinc-600'}`} style={{
                      backgroundColor: color.hex
                    }} title={color.name} />)}
                      </div>
                    </div>

                    {background.type === 'gradient' && <>
                        <div className="space-y-2">
                          <label className="text-[10px] font-bold uppercase tracking-widest text-zinc-500">
                            Второй цвет
                          </label>
                          <div className="grid grid-cols-5 gap-2">
                            {COLOR_OPTIONS.map(color => <button type="button" key={color.value} onClick={() => setBackground({
                        ...background,
                        color2: color.value
                      })} className={`aspect-square rounded-sm border-2 transition-all ${background.color2 === color.value ? 'border-white scale-110' : 'border-zinc-800 hover:border-zinc-600'}`} style={{
                        backgroundColor: color.hex
                      }} title={color.name} />)}
                          </div>
                        </div>
                        <div className="space-y-2">
                          <div className="flex justify-between">
                            <label className="text-[10px] font-bold uppercase tracking-widest text-zinc-500">
                              Угол: {background.angle}°
                            </label>
                          </div>
                          <input type="range" min="0" max="360" value={background.angle} onChange={e => setBackground({
                      ...background,
                      angle: Number(e.target.value)
                    })} className="w-full accent-blue-600" />
                        </div>
                      </>}

                    <div className="space-y-2">
                      <label htmlFor="pattern-select" className="text-[10px] font-bold uppercase tracking-widest text-zinc-500">
                        Паттерн
                      </label>
                      <select id="pattern-select" value={background.pattern} onChange={e => setBackground({
                    ...background,
                    pattern: e.target.value as BackgroundType['pattern']
                  })} className="w-full bg-black border border-zinc-800 p-2 text-white text-sm focus:border-blue-600 focus:outline-none rounded-sm">
                        {PATTERNS.map(p => <option key={p} value={p}>
                            {p.charAt(0).toUpperCase() + p.slice(1)}
                          </option>)}
                      </select>
                    </div>
                  </div>}
              </div>

              <div className="border-b border-white/5">
                <SectionHeader id="presets" title="Стили" icon={Layout} />
                {expandedSection === 'presets' && <div className="p-6 grid grid-cols-2 gap-3 bg-black/20">
                    {['Minimal', 'Bold', 'Elegant', 'Neon', 'Retro', 'Corporate'].map(style => <button type="button" key={style} className="p-4 border border-zinc-800 bg-black hover:border-blue-600 hover:bg-blue-600/5 transition-all rounded-sm text-center group">
                        <span className="text-xs font-bold uppercase tracking-wider text-zinc-400 group-hover:text-white">
                          {style}
                        </span>
                      </button>)}
                  </div>}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>;
}