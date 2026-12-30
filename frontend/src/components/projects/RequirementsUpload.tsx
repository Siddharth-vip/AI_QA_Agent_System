import { useRef, useState, type ChangeEvent, type DragEvent } from 'react'
import { FileText, FileUp, X } from 'lucide-react'
import { formatFileSize } from '../../services/projectUtils'

interface RequirementsUploadProps {
  file: File | null
  error?: string
  onFileChange: (file: File | null) => void
}

const allowedExtensions = new Set(['pdf', 'docx', 'txt', 'md'])

export function RequirementsUpload({ file, error, onFileChange }: RequirementsUploadProps) {
  const inputRef = useRef<HTMLInputElement>(null)
  const [dragging, setDragging] = useState(false)
  const [formatError, setFormatError] = useState('')

  function acceptFile(candidate: File | undefined) {
    if (!candidate) return
    const extension = candidate.name.split('.').pop()?.toLowerCase()
    if (!extension || !allowedExtensions.has(extension)) {
      setFormatError('Unsupported file format. Choose a PDF, DOCX, TXT or MD file.')
      onFileChange(null)
      return
    }
    setFormatError('')
    onFileChange(candidate)
  }

  function handleSelection(event: ChangeEvent<HTMLInputElement>) {
    acceptFile(event.currentTarget.files?.[0])
    event.currentTarget.value = ''
  }

  function handleDrop(event: DragEvent<HTMLDivElement>) {
    event.preventDefault()
    setDragging(false)
    acceptFile(event.dataTransfer.files[0])
  }

  return (
    <div className="project-field">
      <span className="project-label">Requirements document <span className="project-required">*</span></span>
      <input
        ref={inputRef}
        className="sr-only"
        type="file"
        accept=".pdf,.docx,.txt,.md,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document,text/plain,text/markdown"
        onChange={handleSelection}
        aria-label="Choose requirements document"
      />

      {file ? (
        <div className="project-file-selected">
          <span className="project-file-icon"><FileText size={19} aria-hidden="true" /></span>
          <span className="project-file-copy">
            <span className="project-file-name">{file.name}</span>
            <span className="project-file-size">{formatFileSize(file.size)}</span>
          </span>
          <button
            className="project-file-replace"
            type="button"
            onClick={() => inputRef.current?.click()}
          >
            Replace
          </button>
          <button
            className="project-file-remove"
            type="button"
            aria-label={`Remove ${file.name}`}
            onClick={() => onFileChange(null)}
          >
            <X size={16} aria-hidden="true" />
          </button>
        </div>
      ) : (
        <div
          className={`project-upload-zone${dragging ? ' dragging' : ''}${error ? ' has-error' : ''}`}
          onDragEnter={(event) => {
            event.preventDefault()
            setDragging(true)
          }}
          onDragOver={(event) => event.preventDefault()}
          onDragLeave={(event) => {
            if (!(event.relatedTarget instanceof Node) || !event.currentTarget.contains(event.relatedTarget)) {
              setDragging(false)
            }
          }}
          onDrop={handleDrop}
        >
          <span className="project-upload-icon"><FileUp size={20} aria-hidden="true" /></span>
          <p><button type="button" onClick={() => inputRef.current?.click()}>Choose a file</button> or drag it here</p>
          <span className="project-upload-hint">PDF, DOCX, TXT or MD</span>
        </div>
      )}
      {(formatError || error) && <p className="project-field-error" role="alert">{formatError || error}</p>}
    </div>
  )
}
