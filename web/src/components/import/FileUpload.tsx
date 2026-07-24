import { useState, useRef } from 'react';
import { useTranslation } from 'react-i18next';
import { Button } from '../ui/button';
import { Card, CardContent } from '../ui/card';

interface FileUploadProps {
  accountId: string;
  onUpload: (file: File) => void;
}

export function FileUpload({ accountId: _accountId, onUpload }: FileUploadProps) {
  const { t } = useTranslation('import');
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
              {t('dragDropHint')}
            </p>
            <p className="text-muted-foreground mb-4">{t('or')}</p>
            <Button variant="outline" onClick={() => inputRef.current?.click()}>
              {t('browseFiles')}
            </Button>
          </div>
        </form>
      </CardContent>
    </Card>
  );
}
