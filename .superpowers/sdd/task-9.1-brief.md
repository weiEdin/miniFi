### Task 9.1: Create FileUpload component

**Files:**
- Create: `web/src/components/import/FileUpload.tsx`
- Create: `web/src/hooks/useImport.ts`

**Interfaces:**
- Consumes: `api.import.upload()`
- Produces: FileUpload component

- [ ] **Step 1: Create useImport hook**

```typescript
// web/src/hooks/useImport.ts
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '../lib/api';

export function useImport() {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: ({ file, accountId }: { file: File; accountId: string }) => 
      api.import.upload(file, accountId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['assets'] });
    },
  });
}
```

- [ ] **Step 2: Create FileUpload component**

```tsx
// web/src/components/import/FileUpload.tsx
import { useState, useRef } from 'react';
import { Button } from '../ui/button';
import { Card, CardContent } from '../ui/card';

interface FileUploadProps {
  accountId: string;
  onUpload: (file: File) => void;
}

export function FileUpload({ accountId, onUpload }: FileUploadProps) {
  const [dragActive, setDragActive] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      onUpload(e.dataTransfer.files[0]);
    }
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    e.preventDefault();
    if (e.target.files && e.target.files[0]) {
      onUpload(e.target.files[0]);
    }
  };

  return (
    <Card className={`border-2 border-dashed ${dragActive ? 'border-primary' : 'border-muted'}`}>
      <CardContent className="p-8">
        <form onDragEnter={handleDrag} onDragLeave={handleDrag} onDragOver={handleDrag} onDrop={handleDrop}>
          <input
            ref={inputRef}
            type="file"
            className="hidden"
            accept=".csv,.pdf"
            onChange={handleChange}
          />
          
          <div className="text-center">
            <div className="text-4xl mb-4">📁</div>
            <p className="text-lg font-medium mb-2">
              Drag & Drop CSV/PDF here
            </p>
            <p className="text-muted-foreground mb-4">or</p>
            <Button variant="outline" onClick={() => inputRef.current?.click()}>
              Browse Files
            </Button>
          </div>
        </form>
      </CardContent>
    </Card>
  );
}
```

- [ ] **Step 3: Commit**

```bash
git add web/src/
git commit -m "feat: create FileUpload component"
```

