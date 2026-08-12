import { useCallback, useState } from 'react'
import { uploadFile } from '../api'
import './FileUpload.css'

interface Props {
  onUploaded: (path: string, filename: string) => void
}

export default function FileUpload({ onUploaded }: Props) {
  const [isDragging, setIsDragging] = useState(false)
  const [uploading, setUploading] = useState(false)
  const [uploaded, setUploaded] = useState<{ name: string; path: string } | null>(null)
  const [error, setError] = useState<string | null>(null)

  const handleFile = useCallback(
    async (file: File) => {
      if (!file.name.endsWith('.csv')) {
        setError('Only .csv files are supported.')
        return
      }
      setError(null)
      setUploading(true)
      try {
        const res = await uploadFile(file)
        setUploaded({ name: res.filename, path: res.saved_path })
        onUploaded(res.saved_path, res.filename)
      } catch (e) {
        setError(e instanceof Error ? e.message : 'Upload failed')
      } finally {
        setUploading(false)
      }
    },
    [onUploaded],
  )

  const onDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault()
      setIsDragging(false)
      const file = e.dataTransfer.files[0]
      if (file) handleFile(file)
    },
    [handleFile],
  )

  const onChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) handleFile(file)
  }

  return (
    <div className={`fu-root ${isDragging ? 'fu-drag' : ''} ${uploaded ? 'fu-uploaded' : ''}`}
      onDragOver={(e) => { e.preventDefault(); setIsDragging(true) }}
      onDragLeave={() => setIsDragging(false)}
      onDrop={onDrop}
    >
      <label className="fu-label" htmlFor="fu-input">
        {uploading ? (
          <span className="fu-uploading">
            <span className="animate-spin fu-spinner">⟳</span>
            Uploading…
          </span>
        ) : uploaded ? (
          <span className="fu-done">
            <span>✅</span>
            <span className="fu-filename">{uploaded.name}</span>
            <span className="fu-change">Click to change</span>
          </span>
        ) : (
          <span className="fu-prompt">
            <span className="fu-prompt-icon">📂</span>
            <span>Drop CSV here or <u>browse</u></span>
          </span>
        )}
      </label>
      <input
        id="fu-input"
        type="file"
        accept=".csv"
        onChange={onChange}
        className="fu-hidden"
        disabled={uploading}
      />
      {error && <div className="fu-error">{error}</div>}
    </div>
  )
}
