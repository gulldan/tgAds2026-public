import React from 'react';
import { GeneratorForm } from '../components/GeneratorForm';
export function GeneratorPage() {
  return <div className="relative min-h-screen pt-20">
      <main className="mx-auto max-w-[1400px] px-6 py-12 lg:px-12 lg:py-24">
        <div className="grid gap-16 lg:grid-cols-12 lg:gap-24 items-start">
          {/* Left Column: Typography */}
          <div className="lg:col-span-7 space-y-12 pt-8">
            <h1 className="text-6xl font-black tracking-tighter text-white sm:text-8xl lg:text-9xl leading-[0.85]">
              СОЗДАВАЙТЕ
              <br />
              <span className="text-zinc-800">БАННЕРЫ</span>
              <br />
              ЗА СЕКУНДЫ
            </h1>

            <div className="max-w-xl space-y-8">
              <p className="text-xl leading-relaxed text-zinc-400 font-light border-l border-blue-600 pl-6">
                Опишите идею — получите готовые баннеры высокого разрешения для
                ваших маркетинговых кампаний. Искусственный интеллект сделает
                всю работу за вас.
              </p>


            </div>
          </div>

          {/* Right Column: Form */}
          <div className="lg:col-span-5 lg:sticky lg:top-32">
            <GeneratorForm />
          </div>
        </div>
      </main>
    </div>;
}