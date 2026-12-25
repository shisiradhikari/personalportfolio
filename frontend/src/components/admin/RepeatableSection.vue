<script setup lang="ts" generic="T extends object">
import AppIcon from '@/components/common/AppIcon.vue'
import { plural } from '@/utils/format'

const props = defineProps<{
  title: string
  addLabel: string
  itemLabel: string
  unit: [one: string, many: string]
  create: () => T
}>()
const items = defineModel<T[]>({ required: true })

// Stable keys, so removing one entry does not move focus or text between the others.
const keys = new WeakMap<object, number>()
let nextKey = 0
function keyOf(item: T) {
  if (!keys.has(item)) keys.set(item, nextKey++)
  return keys.get(item)!
}

function move(index: number, delta: number) {
  const [item] = items.value.splice(index, 1)
  items.value.splice(index + delta, 0, item)
}
</script>

<template>
  <section class="card flex flex-col gap-gutter-md" :aria-label="title">
    <div class="flex flex-wrap items-center justify-between gap-gutter-sm">
      <div class="flex items-center gap-gutter-sm">
        <h2 class="text-title-lg">{{ title }}</h2>
        <span class="text-label-sm text-on-surface-variant">{{ plural(items.length, ...unit) }}</span>
      </div>
      <button type="button" class="btn-secondary" @click="items.push(props.create())">
        <AppIcon name="add" />{{ addLabel }}
      </button>
    </div>
    <slot name="intro" />
    <div
      v-for="(item, index) in items"
      :key="keyOf(item)"
      class="flex flex-col gap-gutter-sm rounded border border-outline-variant bg-surface-lowest p-gutter-md"
    >
      <div class="flex items-center justify-between gap-gutter-sm">
        <span class="eyebrow">{{ itemLabel }} {{ index + 1 }}</span>
        <div class="flex gap-gutter-xs">
          <button
            type="button"
            class="btn-icon"
            :disabled="index === 0"
            :aria-label="`Move ${itemLabel} ${index + 1} up`"
            title="Move up"
            @click="move(index, -1)"
          >
            ↑
          </button>
          <button
            type="button"
            class="btn-icon"
            :disabled="index === items.length - 1"
            :aria-label="`Move ${itemLabel} ${index + 1} down`"
            title="Move down"
            @click="move(index, 1)"
          >
            ↓
          </button>
          <button
            type="button"
            class="btn-remove"
            :aria-label="`Remove ${itemLabel} ${index + 1}`"
            title="Remove"
            @click="items.splice(index, 1)"
          >
            <AppIcon name="delete" />
          </button>
        </div>
      </div>
      <slot :item="item" />
    </div>
  </section>
</template>
