import type { DocumentNode } from '@/types/formatting'

export function findNodeById(
  nodes: DocumentNode[],
  id: string | null,
): DocumentNode | null {
  if (!id) return null

  for (const node of nodes) {
    if (node.id === id) return node

    const found = findNodeById(node.children, id)
    if (found) return found
  }

  return null
}