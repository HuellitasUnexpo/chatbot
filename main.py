from gspread.spreadsheet import Spreadsheet
from telegram import Update
from google.oauth2.service_account import Credentials
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters
from telegram import ReplyKeyboardMarkup, KeyboardButton  # Importación añadida
from gspread_formatting import CellFormat, color, textFormat, format_cell_range, set_column_width
import gspread


TOKEN = "8162172311:AAGLQSKKrNwLDKVvo0Jsu9a3jWkkwPwleJ8"


scopes = [
    "https://www.googleapis.com/auth/spreadsheets"
]

creds = Credentials.from_service_account_file("huellitas-unexpo-e4ee69f03983.json", scopes=scopes)
client = gspread.authorize(creds)

sheet_id = "1iU63QIw3v4If8Glg4mnRViC_x4uNpgxI8gLIjeJoU-k"
sheet = client.open_by_key(sheet_id).sheet1 # Abrir la hoja de calculo



# Mensaje de bienvenida y comandos disponibles
MENSAJE_BIENVENIDA = (
    "👋 ¡Bienvenido al bot de Ayuda para Animales: Huellitas Unexpo!\n\n"
    "Estos son los comandos disponibles:\n"
    "✅ /reportar - Reporta un animal en necesidad.\n"
    "💚 /donacion - Información para hacer una donación.\n"
    "🐶 /adoptar - Ver los animalitos disponibles para adopción.\n\n"
    "Estoy para ayudarte ❤️"
)

# Mensaje de adopción

MENSAJE_ADOPTAR = (
    "🐾 *¡Dale un hogar a un amigo peludo!* 🐾\n\n"
    "En nuestro campus universitario hay muchos perritos y gatitos "
    "buscando un hogar lleno de amor. ¿Te gustaría adoptar a un compañero fiel?\n\n"
    "✨ *Beneficios de adoptar:*\n"
    "• Un amigo incondicional\n"
    "• Reduces el abandono animal\n"
    "• Mejoras tu salud emocional\n"
    "• Le das una segunda oportunidad\n\n"
    "📲 Conoce a nuestros peluditos disponibles:\n"
    "Visita nuestro Instagram [@huellitas_unexpo](https://www.instagram.com/huellitas_unexpo?igsh=MXFnc3pmM29vcGJyZw==) "
    "para ver fotos y características de cada uno.\n\n"
    "💚 *La adopción es un acto de amor y responsabilidad.*\n"
    "¡Transforma una vida hoy! 🐶🐱"
)

# Mensaje de opciones para donar
MENSAJE_DONACION = (
    
    "👋 ¡Bienvenido al bot de Ayuda para Animales: Huellitas Unexpo!\n\n"
    "Estos son los métodos disponibles:\n\n"
    "Donación Monetaria:\n"
    "Banco de Venezuela (0102)\n"
    "Tlfn: 04241228086\n"
    "6367083\n\n"
    "Sitio para llevar insumos (Medicina, comida, entre otros):\n"
    "La UNEXPO en Caracas se encuentra en el kilómetro 1, vía El Junquito, La Yaguara, Parroquia Antímano, Municipio Libertador.\n\n"
    "Muchas gracias por su ayuda ❤️"
)

# Mensaje para pedirle al usuario que reporte
MENSAJE_REPORTAR = (
    "📝 Por favor, escribe tu reporte sobre el animal en necesidad.\n\n"
    "Incluye si es posible:\n"
    "- Ubicación exacta\n"
    "- Descripción del animal\n"
    "- Condición en que se encuentra\n"
    "- Cualquier información relevante\n\n"
    "Escribe tu mensaje ahora:"
)

# Teclado con botón de Reporte
reply_keyboard = [[KeyboardButton("Reporte")]]
markup = ReplyKeyboardMarkup(reply_keyboard, resize_keyboard=True)

async def say_hello(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(MENSAJE_BIENVENIDA, reply_markup=markup)
    
async def donacion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(MENSAJE_DONACION)

async def adoptar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        MENSAJE_ADOPTAR, 
        parse_mode='Markdown',  # Para formato con negritas y links
        disable_web_page_preview=True  # Para que no muestre vista previa del link
    )


async def reportar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(MENSAJE_REPORTAR)
    # Guardamos que el usuario está en modo reporte
    context.user_data['esperando_reporte'] = True

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if 'esperando_reporte' in context.user_data and context.user_data['esperando_reporte']:
        # Obtenemos los datos del usuario
        user = update.message.from_user
        reporte_texto = update.message.text
        
        # Guardamos en Google Sheets
        try:
            # Añade una nueva fila con: [Fecha, ID Usuario, Nombre Usuario, Reporte]
            sheet.append_row([
                str(update.message.date),
                str(user.id),
                f"{user.first_name} {user.last_name or ''}",
                reporte_texto
            ])
            await update.message.reply_text("✅ Tu reporte ha sido guardado correctamente. ¡Gracias por ayudar!")
        except Exception as e:
            await update.message.reply_text("❌ Ocurrió un error al guardar tu reporte. Por favor intenta más tarde.")
            print(f"Error al guardar en Google Sheets: {e}")
        
        # Limpiamos el estado
        context.user_data['esperando_reporte'] = False
    else:
        # Si no está esperando un reporte, responder normalmente
        await update.message.reply_text("Usa /start para ver los comandos disponibles")


application = ApplicationBuilder().token(TOKEN).build()



#handler: evento y como responde el bot a ese evento
application.add_handler( CommandHandler("start", say_hello ))

application.add_handler( CommandHandler("donacion", donacion ))

application.add_handler(CommandHandler("adoptar", adoptar))

application.add_handler(CommandHandler("reportar", reportar))

application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

application.run_polling(allowed_updates=Update.ALL_TYPES)


