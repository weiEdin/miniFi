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