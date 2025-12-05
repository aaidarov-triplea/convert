import json
from flask import Flask, request, send_file, render_template
import pandas as pd
import os
from datetime import datetime

app = Flask(__name__)


def convert_to_excel(json_data, output_path):

    transfers = json_data.get('transfers', [])
    flat_data = []

    for t in transfers:
        entry = t.get("entry", {})
        entry_type = entry.get("entryType", {})
        transfer = t.get("transfer", {})
        originator = transfer.get("originator", {})
        receiver = transfer.get("receiver", {})
        payment_amount = transfer.get("paymentAmount", {})
        fee_amount = transfer.get("feeAmount", {})
        rec_fee = transfer.get("recieverFeeAmount", {})
        set_amount = transfer.get("settelmentAmount", {})
        recv_amount = transfer.get("receivingAmount", {})
        conversion = transfer.get("conversionRate", {})

        flat_data.append({
            "Дата бизнеса": entry.get("businessDay"),
            "Тип записи": entry_type.get("name"),
            "Сумма записи": entry.get("amount"),
            "Сумма перевода": payment_amount.get("amount"),
            "Валюта перевода": payment_amount.get("currency"),
            "Сумма комиссии отправителя": fee_amount.get("amount"),
            "Сумма комиссии получателя": rec_fee.get("amount"),
            "Сумма к расчету": set_amount.get("amount"),
            "Сумма к получению": recv_amount.get("amount"),
            "Отправитель ID": originator.get("participantId"),
            "Отправитель телефон": originator.get("phoneNumber"),
            "Получатель ID": receiver.get("participantId"),
            "Получатель телефон": receiver.get("phoneNumber"),
            "Дата перевода": transfer.get("transferDate"),
            "Ref. отправителя": transfer.get("originatorReferenceNumber"),
            "Ref. платформы": transfer.get("platformReferenceNumber"),
            "Курс базовый": conversion.get("baseRate"),
            "Курс перевода": conversion.get("transferRate"),
        })

    df = pd.DataFrame(flat_data)
    df.to_excel(output_path, index=False)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload():
    if 'file' not in request.files:
        return "Файл не загружен", 400

    file = request.files['file']

    if file.filename == '':
        return "Файл не выбран", 400

    json_data = json.load(file)

    filename = f"transfers_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    output_path = os.path.join(os.getcwd(), filename)

    convert_to_excel(json_data, output_path)

    return send_file(output_path, as_attachment=True)


if __name__ == '__main__':
    app.run(debug=True)
