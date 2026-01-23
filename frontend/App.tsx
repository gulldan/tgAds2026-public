import React, { useState } from 'react';
import { Navigation } from './components/Navigation';
import { GeneratorPage } from './pages/GeneratorPage';
import { GalleryPage } from './pages/GalleryPage';
import { EditorPage } from './pages/EditorPage';
type Page = 'generator' | 'gallery' | 'editor';
export function App() {
  const [activePage, setActivePage] = useState<Page>('generator');
  const [editorData, setEditorData] = useState<{
    title: string;
    color: string;
  }>({
    title: 'Your Banner',
    color: 'bg-blue-600'
  });
  const handleEditBanner = (title: string, color: string) => {
    setEditorData({
      title,
      color
    });
    setActivePage('editor');
  };
  return <div className="min-h-screen bg-black font-sans text-white selection:bg-blue-600 selection:text-white">
      <Navigation activePage={activePage} onNavigate={setActivePage} />

      {activePage === 'generator' && <GeneratorPage />}
      {activePage === 'gallery' && <GalleryPage onEditBanner={handleEditBanner} />}
      {activePage === 'editor' && <EditorPage onBack={() => setActivePage('gallery')} initialTitle={editorData.title} initialColor={editorData.color} />}
    </div>;
}