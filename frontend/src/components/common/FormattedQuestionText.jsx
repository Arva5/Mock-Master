import React, { useState, useEffect } from 'react'
import katex from 'katex'
import { ZoomIn, ZoomOut, RotateCcw, X } from 'lucide-react'

/**
 * Escapes HTML characters in raw text.
 */
function escapeHtml(str) {
  return str
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;')
}

/**
 * Parses and replaces math expressions ($...$, $$...$$, \(...\), \[...\])
 * with KaTeX rendered HTML strings.
 */
export function renderMathInText(str) {
  if (!str) return ''

  // Regex matching:
  // 1. $$ ... $$ (display)
  // 2. \[ ... \] (display)
  // 3. $ ... $ (inline)
  // 4. \( ... \) (inline)
  const mathRegex = /(\$\$[\s\S]*?\$\$|\\\[[\s\S]*?\\\]|\$[^\$\n]+?\$|\\\([\s\S]*?\\\))/g

  let lastIndex = 0
  let html = ''
  let match

  while ((match = mathRegex.exec(str)) !== null) {
    // Append escaped plain text prior to this math token
    if (match.index > lastIndex) {
      html += escapeHtml(str.substring(lastIndex, match.index))
    }

    const token = match[0]
    let isDisplay = false
    let mathExpr = ''

    if (token.startsWith('$$') && token.endsWith('$$')) {
      isDisplay = true
      mathExpr = token.slice(2, -2).trim()
    } else if (token.startsWith('\\[') && token.endsWith('\\]')) {
      isDisplay = true
      mathExpr = token.slice(2, -2).trim()
    } else if (token.startsWith('\\(') && token.endsWith('\\)')) {
      isDisplay = false
      mathExpr = token.slice(2, -2).trim()
    } else if (token.startsWith('$') && token.endsWith('$')) {
      isDisplay = false
      mathExpr = token.slice(1, -1).trim()
    }

    try {
      html += katex.renderToString(mathExpr, {
        displayMode: isDisplay,
        throwOnError: false,
      })
    } catch {
      html += escapeHtml(token)
    }

    lastIndex = match.index + match[0].length
  }

  if (lastIndex < str.length) {
    html += escapeHtml(str.substring(lastIndex))
  }

  return html
}

/**
 * FormattedMathText renders a single string with KaTeX math.
 */
export function FormattedMathText({ text, className = '' }) {
  if (!text) return null
  const html = renderMathInText(text)
  return (
    <span
      className={className}
      dangerouslySetInnerHTML={{ __html: html }}
    />
  )
}

/**
 * Diagram component with click-to-zoom and lightbox inspection.
 * Preserves 100% original aspect ratio, removes fixed height constraints,
 * and uses width: 100%, height: auto, object-fit: contain.
 */
function DiagramImage({ src, alt }) {
  const [isOpen, setIsOpen] = useState(false)
  const [zoomLevel, setZoomLevel] = useState(1)

  useEffect(() => {
    if (!isOpen) {
      setZoomLevel(1)
      return
    }
    const handleKeyDown = (e) => {
      if (e.key === 'Escape') setIsOpen(false)
    }
    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [isOpen])

  const handleZoomIn = (e) => {
    e.stopPropagation()
    setZoomLevel((prev) => Math.min(prev + 0.3, 3))
  }

  const handleZoomOut = (e) => {
    e.stopPropagation()
    setZoomLevel((prev) => Math.max(prev - 0.3, 0.7))
  }

  const handleReset = (e) => {
    e.stopPropagation()
    setZoomLevel(1)
  }

  return (
    <div className="my-4 w-full flex flex-col items-center">
      <div
        className="group relative w-full max-w-full sm:max-w-2xl md:max-w-3xl flex flex-col items-center cursor-zoom-in"
        onClick={() => setIsOpen(true)}
        role="button"
        tabIndex={0}
        onKeyDown={(e) => {
          if (e.key === 'Enter' || e.key === ' ') setIsOpen(true)
        }}
        aria-label={`Enlarge diagram: ${alt}`}
      >
        <img
          src={src}
          alt={alt}
          className="w-full h-auto rounded-2xl border border-[#E7E7E3] bg-white p-2.5 sm:p-4 shadow-xs object-contain transition-all duration-200 group-hover:border-[#141413] group-hover:shadow-md"
          style={{ width: '100%', height: 'auto', maxHeight: 'none', objectFit: 'contain' }}
          loading="lazy"
        />
        <div className="mt-2 flex items-center gap-1.5 px-3 py-1 rounded-full bg-[#FAF9F6] border border-[#EAEAE5] text-[#6E6E67] text-[11px] font-mono group-hover:text-[#141413] group-hover:border-[#141413] transition-colors">
          <ZoomIn className="w-3.5 h-3.5 text-[#FF4F17]" />
          <span>Click diagram to expand / zoom</span>
        </div>
      </div>

      {/* Lightbox / Zoom View Modal */}
      {isOpen && (
        <div
          className="fixed inset-0 z-50 flex flex-col items-center justify-between bg-black/85 backdrop-blur-md p-3 sm:p-6 select-none"
          onClick={() => setIsOpen(false)}
        >
          {/* Top Control Bar */}
          <div
            className="w-full max-w-5xl flex items-center justify-between text-white pb-3 pt-1 border-b border-white/10"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center gap-2 text-xs sm:text-sm font-medium text-slate-200 truncate pr-2">
              <span className="font-mono text-[10px] sm:text-[11px] bg-white/10 px-2 py-0.5 rounded text-white uppercase tracking-wider">
                Full Diagram
              </span>
              <span className="truncate">{alt}</span>
            </div>

            <div className="flex items-center gap-2 shrink-0">
              <div className="flex items-center bg-white/10 rounded-xl p-1 border border-white/15 gap-1">
                <button
                  type="button"
                  onClick={handleZoomOut}
                  title="Zoom Out"
                  className="p-1.5 rounded-lg hover:bg-white/20 text-white transition-colors cursor-pointer"
                >
                  <ZoomOut className="w-4 h-4" />
                </button>
                <span className="px-1.5 font-mono text-xs text-slate-200 min-w-[48px] text-center">
                  {Math.round(zoomLevel * 100)}%
                </span>
                <button
                  type="button"
                  onClick={handleZoomIn}
                  title="Zoom In"
                  className="p-1.5 rounded-lg hover:bg-white/20 text-white transition-colors cursor-pointer"
                >
                  <ZoomIn className="w-4 h-4" />
                </button>
                <button
                  type="button"
                  onClick={handleReset}
                  title="Reset Zoom"
                  className="p-1.5 rounded-lg hover:bg-white/20 text-slate-300 hover:text-white transition-colors cursor-pointer"
                >
                  <RotateCcw className="w-4 h-4" />
                </button>
              </div>

              <button
                type="button"
                onClick={() => setIsOpen(false)}
                title="Close (Esc)"
                className="p-2 rounded-xl bg-white/10 hover:bg-rose-600/80 text-white transition-colors cursor-pointer border border-white/15"
              >
                <X className="w-5 h-5" />
              </button>
            </div>
          </div>

          {/* Scrollable / Zoomable Display Area */}
          <div
            className="flex-1 w-full max-w-5xl overflow-auto flex items-center justify-center p-2 sm:p-4 my-2"
            onClick={() => setIsOpen(false)}
          >
            <div
              className="transition-transform duration-150 ease-out flex items-center justify-center min-w-full"
              style={{ transform: `scale(${zoomLevel})`, transformOrigin: 'center center' }}
              onClick={(e) => e.stopPropagation()}
            >
              <img
                src={src}
                alt={alt}
                className="max-w-full h-auto bg-white rounded-xl shadow-2xl border border-white/20 object-contain"
                style={{ width: 'auto', height: 'auto', maxHeight: '82vh', objectFit: 'contain' }}
              />
            </div>
          </div>

          {/* Footer instruction */}
          <div className="text-[11px] font-mono text-slate-400 pb-1">
            Press <kbd className="px-1.5 py-0.5 rounded bg-white/10 text-white text-[10px]">Esc</kbd> or click outside to close
          </div>
        </div>
      )}
    </div>
  )
}

/**
 * FormattedQuestionText renders question problem statements and explanations.
 * It automatically parses and renders embedded markdown image references
 * like ![Figure Description](/pyq/2025/gate_2025_q5.png) as full responsive diagrams,
 * while rendering math expressions using KaTeX.
 */
export function FormattedQuestionText({ text, className = '' }) {
  if (!text) return null

  // Match markdown images: ![alt](url)
  const imageRegex = /!\[(.*?)\]\((.*?)\)/g
  const parts = []
  let lastIndex = 0
  let match

  while ((match = imageRegex.exec(text)) !== null) {
    if (match.index > lastIndex) {
      parts.push({
        type: 'text',
        content: text.substring(lastIndex, match.index),
      })
    }
    parts.push({
      type: 'image',
      alt: match[1] || 'Question Figure',
      src: match[2],
    })
    lastIndex = match.index + match[0].length
  }

  if (lastIndex < text.length) {
    parts.push({
      type: 'text',
      content: text.substring(lastIndex),
    })
  }

  // If no images, render single text block with math
  if (parts.length === 1 && parts[0].type === 'text') {
    const html = renderMathInText(parts[0].content)
    return (
      <span
        className={className}
        dangerouslySetInnerHTML={{ __html: html }}
      />
    )
  }

  return (
    <div className={`space-y-3 ${className}`}>
      {parts.map((part, idx) => {
        if (part.type === 'text') {
          const html = renderMathInText(part.content.trim())
          return (
            <span
              key={idx}
              className="block whitespace-pre-wrap leading-relaxed"
              dangerouslySetInnerHTML={{ __html: html }}
            />
          )
        }
        return (
          <DiagramImage
            key={idx}
            src={part.src}
            alt={part.alt}
          />
        )
      })}
    </div>
  )
}
