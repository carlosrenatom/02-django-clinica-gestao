export const description={
  pt:'Agenda de demonstração no navegador. Marque uma consulta e tente repetir o horário com o mesmo médico ou paciente.',
  en:'Local scheduling demo. Book a visit and try the same time with the same doctor or patient.'
};

export function mount(panel,pt){
  const visits=[];
  const format=new Intl.DateTimeFormat(pt?'pt-BR':'en',{dateStyle:'short',timeStyle:'short'});
  const tomorrow=new Date();
  tomorrow.setDate(tomorrow.getDate()+1);
  tomorrow.setHours(9,0,0,0);
  const initial=new Date(tomorrow-tomorrow.getTimezoneOffset()*60000).toISOString().slice(0,16);
  panel.innerHTML=`
    <form>
      <label>${pt?'Paciente':'Patient'}<select name="patient"><option>Ana Lima</option><option>Bruno Souza</option></select></label>
      <label>${pt?'Médico':'Doctor'}<select name="doctor"><option>Dr. João</option><option>Dra. Rita</option></select></label>
      <label>${pt?'Início':'Start'}<input type="datetime-local" name="start" required value="${initial}"></label>
      <label>${pt?'Duração (min)':'Duration (min)'}<select name="duration"><option>30</option><option>45</option><option>60</option></select></label>
      <button class="primary">${pt?'Agendar':'Book'}</button>
    </form>
    <p class="message" role="status"></p>
    <div class="visits"></div>`;
  const form=panel.querySelector('form');
  const message=panel.querySelector('.message');
  const list=panel.querySelector('.visits');

  function render(){
    list.innerHTML=visits.map(({doctor,patient,start,end},i)=>`
      <div class="row">
        <span>${patient} · ${doctor}<br><small>${format.formatRange(start,end)}</small></span>
        <button data-index="${i}">${pt?'Cancelar':'Cancel'}</button>
      </div>`).join('');
  }

  form.onsubmit=event=>{
    event.preventDefault();
    const {doctor,patient,start,duration}=Object.fromEntries(new FormData(form));
    const time=Date.parse(start);
    const end=time+duration*60000;
    const conflicts=visits.filter(item=>item.start<end && item.end>time);
    if(time<Date.now()){
      message.textContent=pt?'Escolha um horário futuro.':'Choose a future time.';
    }else if(conflicts.some(item=>item.doctor===doctor)){
      message.textContent=pt?'O médico já tem uma consulta nesse horário.':'The doctor is already booked.';
    }else if(conflicts.some(item=>item.patient===patient)){
      message.textContent=pt?'O paciente já tem uma consulta nesse horário.':'The patient is already booked.';
    }else{
      visits.push({doctor,patient,start:time,end});
      visits.sort((a,b)=>a.start-b.start);
      message.textContent=pt?'Consulta agendada.':'Visit booked.';
      render();
    }
  };

  list.onclick=event=>{
    const button=event.target.closest('button');
    if(!button) return;
    visits.splice(Number(button.dataset.index),1);
    message.textContent=pt?'Horário liberado.':'Time slot released.';
    render();
  };
}
