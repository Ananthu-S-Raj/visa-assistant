import { useEffect, useRef, useState } from 'react'
import type { DocumentItem, ChecklistGroup } from '../types'
import { documentsApi } from '../services/api'

interface UseChecklistOptions {
  onError?: (message: string) => void
}

export function useChecklist(visaType?: string, options?: UseChecklistOptions) {
  const [groups, setGroups] = useState<ChecklistGroup[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const optionsRef = useRef(options)
  optionsRef.current = options

  useEffect(() => {
    let cancelled = false
    async function load() {
      setLoading(true)
      try {
        const { data: res } = await documentsApi.getChecklist(visaType)
        if (!cancelled && res.success) {
          setGroups(buildGroups(res.data))
        }
      } catch (err) {
        const msg = err instanceof Error ? err.message : 'Failed to load checklist'
        if (!cancelled) setError(msg)
        if (!cancelled) optionsRef.current?.onError?.(msg)
      } finally {
        if (!cancelled) setLoading(false)
      }
    }
    load()
    return () => { cancelled = true }
  }, [visaType])

  const toggleComplete = async (docId: string) => {
    setGroups((prev) =>
      prev.map((g) => ({
        ...g,
        items: g.items.map((item) =>
          item.id === docId ? { ...item, uploaded: !item.uploaded } : item,
        ),
      })),
    )
    try {
      await documentsApi.markComplete(docId)
    } catch {
      setGroups((prev) =>
        prev.map((g) => ({
          ...g,
          items: g.items.map((item) =>
            item.id === docId ? { ...item, uploaded: !item.uploaded } : item,
          ),
        })),
      )
      optionsRef.current?.onError?.('Failed to update document status')
    }
  }

  const uploadFile = async (docId: string, file: File) => {
    try {
      const { data: res } = await documentsApi.uploadDocument(file, docId)
      if (res.success) {
        setGroups((prev) =>
          prev.map((g) => ({
            ...g,
            items: g.items.map((item) =>
              item.id === docId ? res.data : item,
            ),
          })),
        )
      }
    } catch (err) {
      const msg = err instanceof Error ? err.message : 'Upload failed'
      setError(msg)
      optionsRef.current?.onError?.(msg)
    }
  }

  return { groups, loading, error, toggleComplete, uploadFile }
}

function buildGroups(items: DocumentItem[]): ChecklistGroup[] {
  const map = new Map<string, DocumentItem[]>()
  for (const item of items) {
    const list = map.get(item.category) ?? []
    list.push(item)
    map.set(item.category, list)
  }
  return Array.from(map.entries()).map(([title, list]) => ({
    title,
    items: list,
  }))
}
