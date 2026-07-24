import { useNavigate } from 'react-router-dom';
import { AddAccountWizard } from '../components/assets/AddAccountWizard';
import { api } from '../lib/api';
import { useMutation, useQueryClient } from '@tanstack/react-query';

export function AddAccount() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const mutation = useMutation({
    mutationFn: async ({ accountData, positionData }: any) => {
      const result = await api.accounts.create(accountData) as any;
      if (positionData) {
        await api.positions.create({
          ...positionData,
          account_id: result.account_id,
        });
      }
      return result;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['accounts'] });
      navigate('/accounts');
    },
  });

  return (
    <div className="py-8">
      <AddAccountWizard
        onComplete={(accountData, positionData) => mutation.mutate({ accountData, positionData })}
        onCancel={() => navigate('/accounts')}
      />
    </div>
  );
}
